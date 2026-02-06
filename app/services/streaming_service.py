"""
Improved streaming service using OpenCV for local webcams and RTSP streams
Supports MJPEG streaming via HTTP and WebSocket
"""

import cv2
import threading
import time
from datetime import datetime
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)

class StreamingService:
    """
    Handles live video streaming from cameras using OpenCV
    Supports both local webcams and RTSP streams
    """
    
    def __init__(self):
        self.active_streams: Dict[int, dict] = {}
        self.lock = threading.Lock()
    
    def start_stream(self, camera_source: str, camera_id: int) -> bool:
        """
        Start streaming from a camera source
        camera_source: Can be:
            - Integer (0, 1, 2...) for local webcams
            - RTSP URL string for IP cameras
        """
        try:
            with self.lock:
                if camera_id in self.active_streams:
                    logger.warning(f"Stream {camera_id} already active")
                    return True
            
            logger.info(f"[Streaming] Starting stream for camera {camera_id}: {camera_source}")
            
            # Open camera/stream
            cap = cv2.VideoCapture(camera_source)
            
            if not cap.isOpened():
                logger.error(f"[Streaming] Failed to open camera {camera_id}")
                return False
            
            # Get properties
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30
            
            logger.info(f"[Streaming] Camera {camera_id}: {width}x{height} @ {fps}fps")
            
            # Create stop event and current frame holder
            stop_event = threading.Event()
            frame_data = {
                'frame': None,
                'timestamp': None,
                'frame_count': 0
            }
            frame_lock = threading.Lock()
            
            # Start capture thread
            thread = threading.Thread(
                target=self._capture_frames,
                args=(cap, camera_id, stop_event, frame_lock, frame_data),
                daemon=True
            )
            thread.start()
            
            with self.lock:
                self.active_streams[camera_id] = {
                    'cap': cap,
                    'thread': thread,
                    'stop_event': stop_event,
                    'frame_lock': frame_lock,
                    'frame_data': frame_data,
                    'width': width,
                    'height': height,
                    'fps': fps,
                    'start_time': datetime.utcnow()
                }
            
            logger.info(f"[Streaming] Stream {camera_id} started successfully")
            return True
            
        except Exception as e:
            logger.error(f"[Streaming] Error starting stream {camera_id}: {e}", exc_info=True)
            return False
    
    def _capture_frames(self, cap, camera_id, stop_event, frame_lock, frame_data):
        """Continuously capture frames from camera"""
        try:
            while not stop_event.is_set():
                ret, frame = cap.read()
                
                if not ret:
                    logger.warning(f"[Streaming] Failed to read frame from {camera_id}")
                    time.sleep(0.1)
                    continue
                
                # Resize for web streaming (reduce bandwidth)
                frame = cv2.resize(frame, (640, 480))
                
                with frame_lock:
                    frame_data['frame'] = frame
                    frame_data['timestamp'] = datetime.utcnow()
                    frame_data['frame_count'] += 1
                
                time.sleep(0.033)  # ~30fps
        
        except Exception as e:
            logger.error(f"[Streaming] Error in capture thread {camera_id}: {e}")
        finally:
            cap.release()
            logger.info(f"[Streaming] Camera {camera_id} released")
    
    def get_frame_jpeg(self, camera_id: int, quality: int = 80) -> Optional[bytes]:
        """Get current frame as JPEG"""
        try:
            if camera_id not in self.active_streams:
                return None
            
            stream_info = self.active_streams[camera_id]
            
            with stream_info['frame_lock']:
                frame = stream_info['frame_data']['frame']
            
            if frame is None:
                return None
            
            # Encode to JPEG
            ret, jpeg = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
            return jpeg.tobytes() if ret else None
            
        except Exception as e:
            logger.error(f"[Streaming] Error getting frame {camera_id}: {e}")
            return None
    
    def stop_stream(self, camera_id: int) -> bool:
        """Stop streaming from camera"""
        try:
            with self.lock:
                if camera_id not in self.active_streams:
                    return False
                
                stream_info = self.active_streams[camera_id]
                stream_info['stop_event'].set()
            
            # Wait for thread to finish
            stream_info['thread'].join(timeout=2)
            
            with self.lock:
                del self.active_streams[camera_id]
            
            logger.info(f"[Streaming] Stream {camera_id} stopped")
            return True
            
        except Exception as e:
            logger.error(f"[Streaming] Error stopping stream {camera_id}: {e}")
            return False
    
    def get_stream_info(self, camera_id: int) -> Optional[dict]:
        """Get stream information"""
        if camera_id not in self.active_streams:
            return None
        
        stream_info = self.active_streams[camera_id]
        frame_data = stream_info['frame_data']
        
        return {
            'camera_id': camera_id,
            'width': stream_info['width'],
            'height': stream_info['height'],
            'fps': stream_info['fps'],
            'frame_count': frame_data['frame_count'],
            'start_time': stream_info['start_time'].isoformat(),
            'duration': (datetime.utcnow() - stream_info['start_time']).total_seconds()
        }
    
    def cleanup(self):
        """Clean up all streams"""
        camera_ids = list(self.active_streams.keys())
        for camera_id in camera_ids:
            self.stop_stream(camera_id)
        logger.info("[Streaming] All streams cleaned up")


# Global instance
streaming_service = StreamingService()
