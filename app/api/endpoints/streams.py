"""
Streaming API endpoints - provides MJPEG streams for live camera viewing
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.database import Camera
from app.utils.dependencies import get_current_user
from app.models.database import User
from app.services.streaming_service import streaming_service
import time

router = APIRouter(prefix="/api/streams", tags=["streaming"])

@router.post("/{camera_id}/start")
def start_stream(
    camera_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start streaming from a camera"""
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
    
    # Try to determine camera source
    # If RTSP URL exists, use that; otherwise treat as local camera index
    camera_source = camera.rtsp_url or str(camera.id - 1)
    
    success = streaming_service.start_stream(camera_source, camera_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start stream"
        )
    
    return {
        "message": "Stream started",
        "camera_id": camera_id,
        "camera_name": camera.name
    }

@router.get("/{camera_id}")
def stream_camera(
    camera_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get MJPEG stream from camera
    Access at: /api/streams/{camera_id}
    """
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
    
    # Start stream if not already running
    if camera_id not in streaming_service.active_streams:
        camera_source = camera.rtsp_url or str(camera.id - 1)
        streaming_service.start_stream(camera_source, camera_id)
    
    def generate():
        """Generate MJPEG stream"""
        while True:
            try:
                jpeg_data = streaming_service.get_frame_jpeg(camera_id)
                
                if jpeg_data:
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n'
                           b'Content-Length: ' + str(len(jpeg_data)).encode() + b'\r\n\r\n'
                           + jpeg_data + b'\r\n')
                else:
                    time.sleep(0.1)
            except Exception as e:
                print(f"Stream error: {e}")
                break
    
    return StreamingResponse(
        generate(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

@router.post("/{camera_id}/stop")
def stop_stream(
    camera_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Stop streaming from camera"""
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Camera not found"
        )
    
    streaming_service.stop_stream(camera_id)
    
    return {"message": "Stream stopped", "camera_id": camera_id}

@router.get("/{camera_id}/info")
def get_stream_info(
    camera_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get streaming information"""
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Camera not found"
        )
    
    info = streaming_service.get_stream_info(camera_id)
    
    if not info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stream not active"
        )
    
    return info
