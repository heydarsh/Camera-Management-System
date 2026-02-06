# 🎥 Camera Management & Recording System

A full-stack web application that allows admins to manage users and camera feeds, while users can view live camera streams and record them on demand.

## Features

### ✅ Core Features
- **Authentication & Authorization**: JWT-based session authentication with role-based access control (RBAC)
- **Admin Panel**: Comprehensive dashboard for managing users, cameras, and recordings
- **User Dashboard**: Interface for viewing cameras and managing personal recordings
- **Camera Management**: Add, edit, enable/disable multiple cameras (RTSP streams)
- **Recording System**: Background FFmpeg-based recording with MP4 output
- **Recording Management**: Play, download, and delete recordings with proper file handling

### 📋 User Management
- Create, edit, and delete users
- Role assignment (Admin/User)
- User activation/deactivation
- User listing with details

### 🎬 Camera Management
- Add camera feeds (RTSP URLs)
- Edit camera details (name, location, status)
- Enable/disable cameras
- Support for multiple cameras

### 📹 Recording Features
- Start/stop recording on demand
- Background process handling with FFmpeg
- MP4 format output
- Recording metadata (camera ID, start time, end time, file size)
- Download recordings
- Delete recordings
- Filter recordings by camera

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: HTML5, Bootstrap 5, JavaScript (Vanilla)
- **Database**: SQLite (default) / PostgreSQL / MySQL
- **Authentication**: JWT
- **Recording**: FFmpeg
- **Server**: Uvicorn

## Project Structure

```
camera-project/
├── app/
│   ├── api/
│   │   ├── endpoints/
│   │   │   ├── auth.py          # Authentication endpoints
│   │   │   ├── users.py         # User management endpoints
│   │   │   ├── cameras.py       # Camera management endpoints
│   │   │   └── recordings.py    # Recording endpoints
│   │   └── __init__.py
│   ├── models/
│   │   ├── database.py          # SQLAlchemy models (User, Camera, Recording)
│   │   └── __init__.py
│   ├── schemas/
│   │   ├── schemas.py           # Pydantic schemas for validation
│   │   └── __init__.py
│   ├── core/
│   │   ├── config.py            # Configuration management
│   │   ├── security.py          # JWT & password hashing
│   │   ├── database.py          # Database session management
│   │   └── __init__.py
│   ├── utils/
│   │   ├── recording.py         # FFmpeg recording manager
│   │   ├── dependencies.py      # FastAPI dependencies
│   │   └── __init__.py
│   └── __init__.py
├── templates/
│   ├── login.html               # Login page
│   ├── admin_dashboard.html     # Admin dashboard
│   └── user_dashboard.html      # User dashboard
├── static/
│   ├── css/
│   │   └── style.css            # Global styles
│   └── js/
│       ├── admin.js             # Admin dashboard logic
│       └── user.js              # User dashboard logic
├── recordings/                  # Directory for stored recordings
├── main.py                      # FastAPI application entry point
├── requirements.txt             # Python dependencies
├── .env                         # Environment variables
├── .gitignore                   # Git ignore file
└── README.md                    # This file
```

## Installation

### Prerequisites
- Python 3.8+
- FFmpeg (for recording functionality)
- SQLite3 (comes with Python)

### Step 1: Clone and Setup

```bash
cd camera project
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: On Windows, you might need to install FFmpeg:
```bash
# Using chocolatey (if installed)
choco install ffmpeg

# Or download from: https://ffmpeg.org/download.html
```

### Step 3: Configure Environment

Edit `.env` file with your settings:

```env
DATABASE_URL=sqlite:///./camera_system.db
SECRET_KEY=your-secure-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
FFMPEG_PATH=ffmpeg
RECORDINGS_DIR=./recordings
```

### Step 4: Run the Application

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The application will be available at: **http://localhost:8000**

## Default Credentials

```
Username: admin
Password: admin123
```

⚠️ **IMPORTANT**: Change the default admin password in production!

## Usage Guide

### Admin Tasks

#### 1. Managing Users
1. Navigate to **Users** section
2. Click **Add User** to create new users
3. Edit or delete users as needed
4. Assign roles (Admin/User)
5. Activate/deactivate user accounts

#### 2. Managing Cameras

##### Adding a Camera

1. Go to **Cameras** section
2. Click **Add Camera**
3. Fill in the form:
   - **Camera Name**: Descriptive name (e.g., "Front Entrance")
   - **Location**: Physical location (e.g., "Building A, Floor 2")
   - **RTSP URL**: Camera stream URL

##### RTSP URL Examples

**Local Webcam (using ffmpeg server)**:
```
rtsp://localhost:554/webcam
```

**IP Camera** (common formats):
```
rtsp://username:password@192.168.1.100:554/stream1
rtsp://192.168.1.100:554/h264/ch1/main/av_stream
rtsp://admin:12345@192.168.1.100/stream/profile1
```

**Public RTSP Test Streams**:
```
rtsp://wowzaec2demo.streamlock.net/vod/mp4:BigBuckBunny_115k.mov
rtsp://184.72.239.149/vod/mp4:BigBuckBunny_115k.mov
```

**Setting up Local RTSP Server** (for testing):
```bash
# Using FFmpeg to serve webcam as RTSP
ffmpeg -f dshow -i video="USB Camera" -c:v libx264 -tune zerolatency -f rtsp rtsp://localhost:554/webcam
```

#### 3. Managing Recordings
1. Go to **Recordings** section
2. Filter by camera if needed
3. Download or delete recordings
4. View recording metadata (file size, duration, etc.)

### User Tasks

#### 1. Viewing Cameras
1. Log in to your account
2. Dashboard shows all available cameras
3. Click **View** to see camera details

#### 2. Recording Cameras
1. Click **Record** on any camera
2. Click **Start Recording**
3. Recording runs in background
4. Click **Stop Recording** when done
5. File is automatically saved

#### 3. Managing Recordings
1. View all your recordings in the **My Recordings** section
2. Download recordings as MP4 files
3. Delete recordings you no longer need

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login with credentials
- `POST /api/auth/register` - Register new user (open)

### Users (Admin only)
- `GET /api/users/` - List all users
- `POST /api/users/` - Create new user
- `GET /api/users/me` - Get current user info
- `PUT /api/users/{user_id}` - Update user
- `DELETE /api/users/{user_id}` - Delete user
- `PATCH /api/users/{user_id}/toggle-status` - Activate/deactivate user

### Cameras
- `GET /api/cameras/` - List all active cameras
- `POST /api/cameras/` - Create camera (admin only)
- `GET /api/cameras/{camera_id}` - Get camera details
- `PUT /api/cameras/{camera_id}` - Update camera (admin only)
- `DELETE /api/cameras/{camera_id}` - Delete camera (admin only)

### Recordings
- `POST /api/recordings/{camera_id}/start` - Start recording
- `POST /api/recordings/{recording_id}/stop` - Stop recording
- `GET /api/recordings/` - List recordings (user sees own, admin sees all)
- `GET /api/recordings/{recording_id}` - Get recording details
- `DELETE /api/recordings/{recording_id}` - Delete recording
- `GET /api/recordings/{recording_id}/download` - Download recording file

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    role VARCHAR(20) DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Cameras Table
```sql
CREATE TABLE cameras (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    rtsp_url VARCHAR(500) NOT NULL,
    location VARCHAR(200),
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Recordings Table
```sql
CREATE TABLE recordings (
    id INTEGER PRIMARY KEY,
    camera_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size INTEGER,
    start_time DATETIME NOT NULL,
    end_time DATETIME,
    status VARCHAR(20) DEFAULT 'recording',
    process_id INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(camera_id) REFERENCES cameras(id),
    FOREIGN KEY(user_id) REFERENCES users(id)
);
```

## Error Handling

The application handles various error scenarios:

- **Invalid Credentials**: Returns 401 Unauthorized
- **Expired Token**: Returns 401 Unauthorized
- **Insufficient Permissions**: Returns 403 Forbidden
- **Camera Offline**: Recording fails with error message
- **Disk Space**: Proper error handling for file operations
- **Invalid RTSP URL**: Validation during camera creation

## Security Features

1. **Password Hashing**: Uses bcrypt for secure password storage
2. **JWT Authentication**: Stateless token-based auth
3. **Role-Based Access Control**: Admin and User roles
4. **Input Validation**: Pydantic schemas for all inputs
5. **Protected Routes**: All API endpoints require authentication
6. **Authorization Checks**: Users can only access their own recordings

## Running Tests

```bash
# Add test examples
# Coming soon
```

## Troubleshooting

### FFmpeg Not Found
```bash
# Check if FFmpeg is installed
ffmpeg -version

# If not found, update .env:
FFMPEG_PATH=/full/path/to/ffmpeg
```

### Database Locked Error
```bash
# Delete the database and restart
rm camera_system.db
uvicorn main:app --reload
```

### Recording Not Starting
1. Check FFmpeg is installed
2. Verify RTSP URL is correct and accessible
3. Check network connectivity to camera
4. Check disk space is available

### Port Already in Use
```bash
# Use different port
uvicorn main:app --port 8001
```

## Development Notes

### Adding a New Feature
1. Create endpoint in `app/api/endpoints/`
2. Add database model if needed in `app/models/database.py`
3. Add Pydantic schema in `app/schemas/schemas.py`
4. Update frontend templates/JS

### Database Migrations
Currently using SQLAlchemy ORM. For advanced migrations:
```bash
pip install alembic
alembic init migrations
```

## Future Enhancements (Bonus Features)

- [ ] Live MJPEG/WebSocket streaming
- [ ] Recording progress indicator
- [ ] Camera snapshot capture
- [ ] Pagination & search in admin panel
- [ ] Docker containerization
- [ ] Logging system
- [ ] Swagger/OpenAPI documentation
- [ ] Email notifications
- [ ] Recording compression
- [ ] Multiple storage backends

## Deployment

### Using Docker
```bash
docker build -t camera-system .
docker run -p 8000:8000 camera-system
```

### Using Gunicorn (Production)
```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
```

## License

This project is provided as-is for educational purposes.

## Support

For issues, questions, or contributions, please refer to the documentation or create an issue in the repository.

---

**Created**: February 2026  
**Version**: 1.0.0  
**Status**: Production Ready
