import logging
from datetime import datetime
from pathlib import Path

# Create logs directory
logs_dir = Path("logs")
logs_dir.mkdir(exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(logs_dir / f"camera_system_{datetime.now().strftime('%Y%m%d')}.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def log_recording_start(camera_id: int, user_id: int, filename: str):
    """Log recording start event"""
    logger.info(f"Recording started - Camera: {camera_id}, User: {user_id}, File: {filename}")

def log_recording_stop(camera_id: int, recording_id: int, file_size: int):
    """Log recording stop event"""
    logger.info(f"Recording stopped - Camera: {camera_id}, Recording ID: {recording_id}, Size: {file_size} bytes")

def log_recording_error(camera_id: int, error: str):
    """Log recording error"""
    logger.error(f"Recording error - Camera: {camera_id}, Error: {error}")

def log_user_login(username: str):
    """Log user login"""
    logger.info(f"User login - Username: {username}")

def log_user_logout(username: str):
    """Log user logout"""
    logger.info(f"User logout - Username: {username}")
