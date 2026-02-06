from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import os
import logging
from app.core.database import get_db
from app.models.database import Recording, Camera
from app.schemas.schemas import RecordingResponse
from app.utils.dependencies import get_current_user
from app.services.recording_service import recording_service
from app.models.database import User
from app.core.config import get_settings

router = APIRouter(prefix="/api/recordings", tags=["recordings"])
logger = logging.getLogger(__name__)
settings = get_settings()

@router.post("/{camera_id}/start")
def start_recording(
    camera_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start recording a camera"""
    # Check if camera exists
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Camera not found"
        )
    
    if not camera.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Camera is inactive"
        )
    
    # For webcam (browser-based recording), just create the record without server-side capture
    if camera.rtsp_url.startswith("webcam://"):
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"webcam_{timestamp}.webm"
        
        recording = Recording(
            camera_id=camera_id,
            user_id=current_user.id,
            filename=filename,
            file_path=os.path.join(settings.RECORDINGS_DIR, filename),
            start_time=datetime.utcnow(),
            status="pending"  # Will be updated when browser uploads file
        )
        
        db.add(recording)
        db.commit()
        db.refresh(recording)
        
        return {
            "message": "Recording ready for browser capture",
            "recording_id": recording.id,
            "status": "ready"
        }
    
    # For RTSP streams, use server-side OpenCV recording
    # Create recording record
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"camera_{camera_id}_{timestamp}.mp4"
    
    recording = Recording(
        camera_id=camera_id,
        user_id=current_user.id,
        filename=filename,
        file_path=os.path.join(settings.RECORDINGS_DIR, filename),
        start_time=datetime.utcnow(),
        status="recording"
    )
    
    db.add(recording)
    db.commit()
    db.refresh(recording)
    
    # Determine camera source
    camera_source = camera.rtsp_url or str(camera.id - 1)
    
    # Start recording
    success = recording_service.start_recording(
        camera_source,
        recording.id,
        filename
    )
    
    if not success:
        recording.status = "failed"
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start recording"
        )
    
    return {
        "message": "Recording started",
        "recording_id": recording.id,
        "filename": filename
    }

@router.post("/{recording_id}/stop")
def stop_recording(
    recording_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Stop a recording"""
    recording = db.query(Recording).filter(Recording.id == recording_id).first()
    
    if not recording:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recording not found"
        )
    
    # Check authorization
    if recording.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    if recording.status != "recording":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Recording is not active"
        )
    
    # Stop recording
    result = recording_service.stop_recording(recording_id)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to stop recording"
        )
    
    # Update database
    recording.status = result['status']
    recording.end_time = datetime.utcnow()
    recording.file_size = result['file_size']
    recording.duration = result['duration']
    db.commit()
    
    return {
        "message": "Recording stopped",
        "recording_id": recording_id,
        "file_size": result['file_size'],
        "duration": result['duration']
    }

@router.get("/", response_model=List[RecordingResponse])
def list_recordings(
    camera_id: int = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get recordings (admin sees all, users see their own)"""
    query = db.query(Recording)
    
    if camera_id:
        query = query.filter(Recording.camera_id == camera_id)
    
    if current_user.role != "admin":
        query = query.filter(Recording.user_id == current_user.id)
    
    recordings = query.all()
    return recordings

@router.get("/{recording_id}", response_model=RecordingResponse)
def get_recording(
    recording_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific recording"""
    recording = db.query(Recording).filter(Recording.id == recording_id).first()
    
    if not recording:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recording not found"
        )
    
    # Check authorization
    if recording.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    return recording

@router.delete("/{recording_id}")
def delete_recording(
    recording_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a recording"""
    recording = db.query(Recording).filter(Recording.id == recording_id).first()
    
    if not recording:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recording not found"
        )
    
    # Check authorization
    if recording.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    # Delete file
    if os.path.exists(recording.file_path):
        os.remove(recording.file_path)
    
    # Delete from database
    db.delete(recording)
    db.commit()
    
    return {"message": "Recording deleted successfully"}

@router.get("/{recording_id}/download")
def download_recording(
    recording_id: int,
    db: Session = Depends(get_db)
):
    """Stream/download a recording file (no auth required - file path is the security)"""
    recording = db.query(Recording).filter(Recording.id == recording_id).first()
    
    if not recording:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recording not found"
        )
    
    if not os.path.exists(recording.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on server"
        )
    
    # Determine media type based on file extension
    if recording.filename.endswith('.webm'):
        media_type = "video/webm"
    else:
        media_type = "video/mp4"
    
    return FileResponse(
        path=recording.file_path,
        filename=recording.filename,
        media_type=media_type
    )


@router.post("/upload")
async def upload_recording(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload a recorded video file from browser"""
    try:
        settings = get_settings()
        
        # Create recordings directory if needed
        os.makedirs(settings.RECORDINGS_DIR, exist_ok=True)
        
        # Generate filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"webcam_{timestamp}.webm"
        file_path = os.path.join(settings.RECORDINGS_DIR, filename)
        
        # Save file
        content = await file.read()
        with open(file_path, 'wb') as f:
            f.write(content)
        
        file_size = os.path.getsize(file_path)
        now = datetime.utcnow()
        
        # Try to get video duration using OpenCV
        duration = 0
        try:
            import cv2
            cap = cv2.VideoCapture(file_path)
            if cap.isOpened():
                fps = cap.get(cv2.CAP_PROP_FPS)
                frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
                if fps > 0:
                    duration = frame_count / fps
                cap.release()
        except Exception as e:
            logger.warning(f"Could not get video duration: {e}")
        
        # Create recording record with both start and end times
        recording = Recording(
            camera_id=2,  # Laptop webcam
            user_id=current_user.id,
            filename=filename,
            file_path=file_path,
            file_size=file_size,
            duration=duration,
            start_time=now,
            end_time=now,  # Set end time to now
            status="completed"
        )
        
        db.add(recording)
        db.commit()
        db.refresh(recording)
        
        return {
            "message": "Recording uploaded successfully",
            "recording_id": recording.id,
            "filename": filename,
            "file_size": file_size,
            "duration": duration
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Upload failed: {str(e)}"
        )

