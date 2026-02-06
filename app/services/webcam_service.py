import cv2
import threading
import logging

logger = logging.getLogger(__name__)


class WebcamService:
    """Service to capture and stream webcam feed"""

    def __init__(self):
        self.cap = None
        self.is_running = False
        self.frame = None
        self.lock = threading.Lock()

    def start(self):
        """Start webcam capture"""
        try:
            self.cap = cv2.VideoCapture(0)  # Default camera (index 0)
            if not self.cap.isOpened():
                logger.error("Failed to open webcam")
                return False

            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)

            self.is_running = True
            # Start capture thread
            threading.Thread(target=self._capture_frames, daemon=True).start()
            logger.info("Webcam service started")
            return True
        except Exception as e:
            logger.error(f"Error starting webcam: {e}")
            return False

    def _capture_frames(self):
        """Continuously capture frames from webcam"""
        while self.is_running:
            try:
                ret, frame = self.cap.read()
                if ret:
                    with self.lock:
                        self.frame = frame
            except Exception as e:
                logger.error(f"Error capturing frame: {e}")
                break

    def get_frame(self):
        """Get current frame as JPEG bytes"""
        with self.lock:
            if self.frame is None:
                return None
            ret, jpeg = cv2.imencode('.jpg', self.frame)
            if ret:
                return jpeg.tobytes()
            return None

    def stop(self):
        """Stop webcam capture"""
        self.is_running = False
        if self.cap:
            self.cap.release()
        logger.info("Webcam service stopped")

    def cleanup(self):
        """Cleanup resources"""
        self.stop()


# Global webcam service instance
webcam_service = WebcamService()
