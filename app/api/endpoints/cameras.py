from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.database import Camera
from app.schemas.schemas import CameraResponse, CameraCreate, CameraUpdate
from app.utils.dependencies import get_current_user, get_admin_user
from app.models.database import User

router = APIRouter(prefix="/api/cameras", tags=["cameras"])

@router.get("/", response_model=List[CameraResponse])
def list_cameras(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all active cameras"""
    cameras = db.query(Camera).filter(Camera.is_active == True).all()
    return cameras

@router.post("/", response_model=CameraResponse)
def create_camera(
    camera_data: CameraCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Create a new camera (admin only)"""
    new_camera = Camera(
        name=camera_data.name,
        rtsp_url=camera_data.rtsp_url,
        location=camera_data.location
    )
    
    db.add(new_camera)
    db.commit()
    db.refresh(new_camera)
    
    return new_camera

@router.get("/{camera_id}", response_model=CameraResponse)
def get_camera(
    camera_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific camera"""
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Camera not found"
        )
    
    return camera

@router.put("/{camera_id}", response_model=CameraResponse)
def update_camera(
    camera_id: int,
    camera_data: CameraUpdate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Update camera details (admin only)"""
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Camera not found"
        )
    
    if camera_data.name:
        camera.name = camera_data.name
    if camera_data.rtsp_url:
        camera.rtsp_url = camera_data.rtsp_url
    if camera_data.location is not None:
        camera.location = camera_data.location
    if camera_data.is_active is not None:
        camera.is_active = camera_data.is_active
    
    db.commit()
    db.refresh(camera)
    
    return camera

@router.delete("/{camera_id}")
def delete_camera(
    camera_id: int,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Delete a camera (admin only)"""
    camera = db.query(Camera).filter(Camera.id == camera_id).first()
    
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Camera not found"
        )
    
    db.delete(camera)
    db.commit()
    
    return {"message": "Camera deleted successfully"}
