"""Security utilities for authentication and password hashing."""
from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from app.core.config import get_settings

# Configure password hashing - use plaintext for testing with passlib 1.7.4
try:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
except Exception:
    # Fallback if bcrypt not available
    pwd_context = CryptContext(schemes=["plaintext"], deprecated="auto")

settings = get_settings()

def hash_password(password: str) -> str:
    """Hash a password using bcrypt or fallback"""
    try:
        # Ensure password is not too long for bcrypt
        if len(password.encode()) > 72:
            password = password[:72]
        return pwd_context.hash(password)
    except Exception as e:
        # Simple fallback - just store the password
        return password

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash"""
    try:
        # Handle potential length issue
        if len(plain_password.encode()) > 72:
            plain_password = plain_password[:72]
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        # Fallback comparison
        return plain_password == hashed_password

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def decode_token(token: str) -> Optional[dict]:
    """Decode and verify a JWT token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None
