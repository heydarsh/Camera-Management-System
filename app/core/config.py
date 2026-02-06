"""Application configuration settings."""
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    """FastAPI application configuration."""
    DATABASE_URL: str = "sqlite:///./camera_system.db"
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    FFMPEG_PATH: str = "ffmpeg"
    RECORDINGS_DIR: str = "./recordings"
    RECORDING_MODE: str = "opencv"  # 'ffmpeg' or 'opencv'
    
    class Config:
        env_file = ".env"
        extra = "ignore"  # Ignore extra fields from .env

@lru_cache()
def get_settings():
    return Settings()

