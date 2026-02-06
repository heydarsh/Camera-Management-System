"""
Improved recording service using OpenCV
Supports both local webcams and RTSP streams
"""

import cv2
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional
import logging
import os

logger = logging.getLogger(__name__)

class RecordingService:
    """
    Records video from camera sources using OpenCV
    """
    
    def __init__(self, recordings_dir: str = "./recordings"):
        self.recordings_dir = Path(recordings_dir)
        self.recordings_dir.mkdir(parents=True, exist_ok=True)
        self.active_recordings: Dict[int, dict] = {}
        self.lock = threading.Lock()
    
    def start_recording(self, camera_source, recording_id: int, filename: str) -> bool:
        """
        Start recording from camera
        camera_source can be: int (webcam index), str (RTSP URL), or str (path)
        """
        try:
            with self.lock:
                if recording_id in self.active_recordings:
                    logger.warning(f"Recording {recording_id} already active")
                    return True
            
            file_path = self.recordings_dir / filename
            
            logger.info(f"[Recording] Starting: {file_path}")
            logger.info(f"[Recording] Source: {camera_source} (type: {type(camera_source).__name__})")
            
            # Convert string integers to int
            if isinstance(camera_source, str) and camera_source.isdigit():
                camera_source = int(camera_source)
            
            # Open camera/stream
            cap = cv2.VideoCapture(camera_source)
            
            if not cap.isOpened():
                logger.error(f"[Recording] Failed to open camera for {recording_id}")
                return False
            
            # Get properties
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30
            
            logger.info(f"[Recording] Properties: {width}x{height} @ {fps}fps")
            
            # Create video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(
                str(file_path),
                fourcc,
                fps,
                (width, height)
            )
            
            if not out.isOpened():
                logger.error(f"[Recording] Failed to create video writer")
                cap.release()
                return False
            
            # Create stop event and thread
            stop_event = threading.Event()
            thread = threading.Thread(
                target=self._record_thread,
                args=(cap, out, recording_id, stop_event),
                daemon=True
            )
            thread.start()
            
            with self.lock:
                self.active_recordings[recording_id] = {
                    'thread': thread,
                    'stop_event': stop_event,
                    'file_path': str(file_path),
                    'cap': cap,
                    'out': out,
                    'start_time': datetime.utcnow(),
                    'frame_count': 0
                }
            
            logger.info(f"[Recording] {recording_id} started successfully")
            return True
            
        except Exception as e:
            logger.error(f"[Recording] Error starting {recording_id}: {e}", exc_info=True)
            return False
    
    def _record_thread(self, cap, out, recording_id, stop_event):
        """Thread function for continuous recording"""
        frame_count = 0
        try:
            while not stop_event.is_set():
                ret, frame = cap.read()
                
                if not ret:
                    logger.warning(f"[Recording] Failed to read frame {recording_id}")
                    time.sleep(0.1)
                    continue
                
                out.write(frame)
                frame_count += 1
                
                if frame_count % 30 == 0:
                    logger.debug(f"[Recording] {recording_id}: {frame_count} frames")
        
        except Exception as e:
            logger.error(f"[Recording] Error in thread {recording_id}: {e}")
        finally:
            logger.info(f"[Recording] Stopping {recording_id} ({frame_count} frames)")
            out.release()
            cap.release()
            
            with self.lock:
                if recording_id in self.active_recordings:
                    self.active_recordings[recording_id]['frame_count'] = frame_count
    
    def stop_recording(self, recording_id: int) -> Optional[dict]:
        """Stop recording and return file info"""
        try:
            with self.lock:
                if recording_id not in self.active_recordings:
                    logger.warning(f"Recording {recording_id} not found")
                    return None
                
                rec_info = self.active_recordings[recording_id]
                rec_info['stop_event'].set()
            
            # Wait for thread (max 5 seconds)
            rec_info['thread'].join(timeout=5)
            
            file_path = rec_info['file_path']
            
            # Get file info
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                duration = (datetime.utcnow() - rec_info['start_time']).total_seconds()
                
                result = {
                    'file_path': file_path,
                    'file_size': file_size,
                    'duration': duration,
                    'frame_count': rec_info.get('frame_count', 0),
                    'status': 'completed'
                }
                
                logger.info(f"[Recording] {recording_id} completed: {file_size} bytes, {duration}s")
                
                with self.lock:
                    del self.active_recordings[recording_id]
                
                return result
            else:
                logger.error(f"[Recording] File not found: {file_path}")
                with self.lock:
                    del self.active_recordings[recording_id]
                return None
            
        except Exception as e:
            logger.error(f"[Recording] Error stopping {recording_id}: {e}")
            return None
    
    def get_recording_status(self, recording_id: int) -> Optional[dict]:
        """Get recording status"""
        if recording_id not in self.active_recordings:
            return None
        
        rec_info = self.active_recordings[recording_id]
        
        return {
            'recording_id': recording_id,
            'frame_count': rec_info.get('frame_count', 0),
            'duration': (datetime.utcnow() - rec_info['start_time']).total_seconds(),
            'status': 'recording'
        }
    
    def cleanup(self):
        """Clean up all recordings"""
        recording_ids = list(self.active_recordings.keys())
        for recording_id in recording_ids:
            self.stop_recording(recording_id)
        logger.info("[Recording] All recordings cleaned up")


# Global instance
recording_service = RecordingService()
