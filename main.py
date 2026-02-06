"""Main FastAPI application entry point for Camera Management System."""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response
from contextlib import asynccontextmanager

from app.core.database import engine
from app.models.database import Base, User
from app.core.security import hash_password
from app.api.endpoints import auth, users, cameras, recordings, streams, webcam
from app.core.config import get_settings
from app.services.recording_service import recording_service
from app.services.streaming_service import streaming_service

# Create tables
Base.metadata.create_all(bind=engine)

# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events"""
    # Startup
    from app.core.database import SessionLocal
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin_user = User(
                username="admin",
                email="admin@camerasystem.com",
                hashed_password=hash_password("admin123"),
                full_name="Administrator",
                role="admin",
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            print("✓ Default admin user created: admin / admin123")
    finally:
        db.close()
    
    yield
    
    # Shutdown
    recording_service.cleanup()
    streaming_service.cleanup()

app = FastAPI(
    title="Camera Management System",
    description="A full-stack application for managing cameras and recordings",
    version="1.0.0",
    lifespan=lifespan
)

settings = get_settings()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(cameras.router)
app.include_router(recordings.router)
app.include_router(streams.router)
app.include_router(webcam.router)

# Favicon handler to prevent 404 errors
@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """Return a simple 1x1 favicon to suppress 404 errors"""
    # Return a minimal ICO file (1x1 transparent pixel)
    favicon_data = bytes([
        0x00, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x01, 0x00, 0x00, 0x01, 0x00,
        0x18, 0x00, 0x30, 0x00, 0x00, 0x00, 0x16, 0x00, 0x00, 0x00, 0x28, 0x00,
        0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x02, 0x00, 0x00, 0x00, 0x01, 0x00,
        0x18, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xff, 0xff, 0xff
    ])
    return Response(
        content=favicon_data,
        media_type="image/x-icon",
        headers={"Cache-Control": "public, max-age=31536000"}
    )

@app.get("/")
def root():
    """Redirect to dashboard"""
    return FileResponse("templates/login.html")

@app.get("/admin/dashboard")
def admin_dashboard():
    """Admin dashboard page"""
    return FileResponse("templates/admin_dashboard.html")

@app.get("/user/dashboard")
def user_dashboard():
    """User dashboard page"""
    return FileResponse("templates/user_dashboard.html")

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="localhost",
        port=8000,
        reload=False,
        log_level="info"
    )