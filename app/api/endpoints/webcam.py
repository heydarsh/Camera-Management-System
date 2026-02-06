from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import logging

from app.core.database import get_db
from app.utils.dependencies import get_current_user
from app.models.database import User
from app.services.webcam_service import webcam_service

router = APIRouter(prefix="/api/webcam", tags=["webcam"])
logger = logging.getLogger(__name__)


@router.post("/start")
def start_webcam(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Start webcam streaming (optional - browser uses getUserMedia directly)"""
    try:
        # Note: Browser now uses getUserMedia() API directly
        # This endpoint is kept for backward compatibility but not required
        return {"message": "Browser camera access available via getUserMedia()", "status": "ready"}
    except Exception as e:
        logger.error(f"Error in webcam start: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stream")
def stream_webcam(current_user: User = Depends(get_current_user)):
    """Stream webcam feed as MJPEG"""
    def generate():
        while webcam_service.is_running:
            frame = webcam_service.get_frame()
            if frame:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n'
                       b'Content-Length: ' + str(len(frame)).encode() + b'\r\n\r\n'
                       + frame + b'\r\n')

    return StreamingResponse(
        generate(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


@router.post("/stop")
def stop_webcam(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Stop webcam streaming"""
    try:
        webcam_service.stop()
        return {"message": "Webcam stopped successfully", "status": "stopped"}
    except Exception as e:
        logger.error(f"Error stopping webcam: {e}")
        raise HTTPException(status_code=500, detail=str(e))
