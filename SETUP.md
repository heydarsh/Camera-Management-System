# 📋 Setup Instructions

Complete guide to set up and run the Camera Management & Recording System.

---

## 🔧 Prerequisites

### System Requirements
- **OS**: Windows 10+ / macOS / Linux
- **Python**: 3.8+
- **FFmpeg**: Required for recording
- **RAM**: 2GB minimum
- **Disk**: 2GB for dependencies + storage for recordings

### Required Software
1. **Python 3.11** - Download from [python.org](https://www.python.org)
2. **FFmpeg** - Download from [ffmpeg.org](https://ffmpeg.org/download.html)
3. **Git** (optional) - For version control

---

## 📥 Installation

### Step 1: Clone/Download Project
```bash
# Clone repository
git clone <repository-url>
cd camera-project

# Or download and extract ZIP
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Install FFmpeg

#### Windows
```bash
# Option 1: Using Chocolatey
choco install ffmpeg

# Option 2: Download and add to PATH
# Download from: https://ffmpeg.org/download.html
# Add to system PATH
```

#### macOS
```bash
# Using Homebrew
brew install ffmpeg
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

#### Verify Installation
```bash
ffmpeg -version
```

### Step 5: Configure Environment
```bash
# Copy example env file
cp .env.example .env  # If exists

# Or create .env with:
cat > .env << EOF
DATABASE_URL=sqlite:///./camera_system.db
SECRET_KEY=your-secret-key-here-change-in-production
FFMPEG_PATH=ffmpeg
RECORDINGS_DIR=./recordings
LOGS_DIR=./logs
ACCESS_TOKEN_EXPIRE_MINUTES=1440
EOF
```

### Step 6: Initialize Database
```bash
# Database creates automatically on first run
# Or manually initialize:
python -c "from app.models.database import Base, engine; Base.metadata.create_all(bind=engine)"
```

---

## 🚀 Running the Application

### Option 1: Direct Run (Development)
```bash
# Activate virtual environment first
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Or simpler
./run.bat  # Windows
./run.sh   # macOS/Linux
```

### Option 2: Docker (Recommended)
```bash
# Build image
docker build -t camera-system .

# Run container
docker run -p 8000:8000 \
  -v $(pwd)/recordings:/app/recordings \
  -v $(pwd)/logs:/app/logs \
  camera-system

# Using docker-compose
docker-compose up -d
```

### Access Application
```
Main App:     http://localhost:8000
Admin Panel:  http://localhost:8000/admin/dashboard
User Panel:   http://localhost:8000/user/dashboard
API Docs:     http://localhost:8000/docs
```

---

## 👤 Default Credentials

### Admin Account
```
Username: admin
Password: admin123
Role: Admin
```

### Create Additional Users
1. Log in as admin
2. Go to Admin Dashboard → User Management
3. Click "Add User"
4. Enter username, email, password
5. Select role (Admin/User)
6. Click Create

---

## 📷 Adding RTSP Cameras

### Step 1: Get Camera Details
Prepare your camera RTSP URL. Format:
```
rtsp://[username]:[password]@[ip]:[port]/[stream]
```

### Step 2: Add in Admin Panel
1. Log in as admin
2. Go to **Camera Management**
3. Click **Add Camera**
4. Fill in details:
   - **Camera Name**: Descriptive name (e.g., "Front Door")
   - **RTSP URL**: Full RTSP URL from your camera
   - **Location**: Physical location (e.g., "Main Entrance")
5. Click **Create Camera**

### Step 3: Enable Camera
- Camera is active by default
- Can be disabled from Camera Management

### Common Camera RTSP URLs

#### Hikvision
```
rtsp://admin:password@192.168.1.100:554/stream1
rtsp://admin:password@192.168.1.100:554/Streaming/Channels/101
```

#### Dahua
```
rtsp://admin:password@192.168.1.100:554/stream
rtsp://admin:password@192.168.1.100:554/stream/ch1/main
```

#### Reolink
```
rtsp://admin:password@192.168.1.100:554/h264Preview_01_main
rtsp://admin:password@192.168.1.100:554/h264Preview_01_sub
```

#### Axis
```
rtsp://admin:password@192.168.1.100/axis-media/media.amp
```

#### Generic IP Cameras
```
rtsp://192.168.1.100:554/stream1
rtsp://192.168.1.100:554/live/ch00_0
```

#### Test Streams (Public Demo)
```
rtsp://wowzaec2demo.streamlock.net/vod/mp4:BigBuckBunny_115k.mov
rtsp://184.72.239.149/vod/mp4:BigBuckBunny_115k.mov
```

---

## 📹 Using Webcam

### Option 1: Browser Webcam (Recommended)
1. Log in as user
2. Go to User Dashboard
3. Select "Laptop Webcam" from camera list
4. Click **Record**
5. Allow browser permission to access camera
6. Start/Stop recording

### Option 2: USB Camera
1. Connect USB camera to computer
2. Add as camera in admin panel:
   - **RTSP URL**: `0` or `webcam://`
   - **Camera Name**: "USB Camera"
3. Users can now record from it

---

## 🎬 Recording Videos

### As a User
1. Log in to your account
2. Go to **User Dashboard**
3. Select a camera from dropdown
4. Click **Record** button
5. In modal, click **Start Recording**
6. Recording starts (you see timer)
7. Click **Stop Recording**
8. Video saves automatically
9. See recording in **My Recordings**

### Recording Features
- ✅ Automatic MP4 format
- ✅ Camera-specific metadata
- ✅ Real-time duration timer
- ✅ File size tracking
- ✅ Server-side storage

### Managing Recordings
- **View**: Click recording to play in browser
- **Download**: Download as MP4 file
- **Delete**: Remove from system and disk
- **Filter**: Search by camera or date

---

## 👨‍💼 Admin Features

### User Management
```
1. View all users
2. Create new user
3. Edit user info
4. Activate/Deactivate users
5. Change user role
6. Delete users
```

### Camera Management
```
1. View all cameras
2. Add new camera
3. Edit camera details
4. Enable/Disable camera
5. Delete camera
6. Test RTSP connection
```

### Recording Management
```
1. View all recordings
2. Filter by camera
3. Filter by user
4. Play in browser
5. Download recording
6. Delete recording
```

---

## 🐛 Troubleshooting

### FFmpeg Not Found
**Error**: `FFmpeg not found in PATH`

**Solution**:
```bash
# Find FFmpeg path
which ffmpeg  # macOS/Linux
where ffmpeg  # Windows

# Update .env
FFMPEG_PATH=/path/to/ffmpeg
```

### Camera Connection Failed
**Error**: `Failed to open camera`

**Causes & Solutions**:
1. **RTSP URL incorrect**: Verify URL format and credentials
2. **Camera offline**: Check network connectivity
3. **Port blocked**: Verify firewall settings
4. **Credentials wrong**: Check username/password

### Database Locked
**Error**: `database is locked`

**Solution**:
```bash
# Stop application
# Delete database
rm camera_system.db

# Restart application
python -m uvicorn main:app --reload
```

### Port Already in Use
**Error**: `Address already in use`

**Solution**:
```bash
# Use different port
python -m uvicorn main:app --port 8001

# Or kill process using port
# Windows: netstat -ano | findstr :8000
# Linux: lsof -i :8000
```

### Recording Not Saving
**Possible causes**:
1. No disk space: `df -h`
2. Permission denied: Check `recordings/` folder permissions
3. FFmpeg error: Check logs in `logs/` directory

### Can't Login
1. Check credentials: Default is `admin/admin123`
2. Check `.env` file settings
3. Check database: `rm camera_system.db` and restart

---

## 📊 File Structure

```
camera-project/
├── app/                          # Application code
│   ├── api/endpoints/            # REST API endpoints
│   ├── models/                   # Database models
│   ├── services/                 # Business logic
│   ├── core/                     # Core functionality
│   └── utils/                    # Utilities
├── templates/                    # HTML templates
├── static/                       # CSS, JS, assets
├── recordings/                   # Video files (auto-created)
├── logs/                         # Log files (auto-created)
├── main.py                       # Application entry point
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Docker config
├── docker-compose.yml            # Docker Compose config
├── .env                          # Environment variables
└── README.md                     # Documentation
```

---

## 📈 Performance Tips

### Recording Quality
- Default: 30 FPS, H.264 codec, MP4 format
- Adjust in `recording_service.py` if needed

### Database Optimization
- Automatic indexing on foreign keys
- Regular backups recommended: `cp camera_system.db camera_system.db.bak`

### Storage Management
- Monitor `recordings/` folder size
- Archive old recordings periodically
- Delete old recordings via admin panel

### Network Optimization
- Use wired connection for cameras if possible
- Reduce stream quality if network limited
- Consider separate recording streams

---

## 🔒 Security Setup

### Production Deployment
```bash
# 1. Change SECRET_KEY in .env
SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")

# 2. Change admin password
# Log in as admin → User Management → Edit admin

# 3. Use HTTPS in production
# Configure reverse proxy (Nginx/Apache)

# 4. Restrict admin access
# Use firewall to limit admin dashboard access

# 5. Regular backups
# Backup database and recordings directory
```

---

## 📞 Support & Help

### Check Logs
```bash
tail -f logs/camera_system_*.log
```

### API Documentation
```
http://localhost:8000/docs
```

### Debug Mode
```bash
# Enable debug logging in .env
DEBUG=True

# Or in code
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## ✅ Verification Checklist

After setup, verify:
- [ ] Application runs on http://localhost:8000
- [ ] Can log in with admin/admin123
- [ ] Admin dashboard accessible
- [ ] Can create a test user
- [ ] Can add a test camera
- [ ] Can start/stop recording
- [ ] Recordings saved in `recordings/` folder
- [ ] Logs created in `logs/` folder
- [ ] API docs accessible at /docs

---

**Last Updated**: February 5, 2026
**Version**: 1.0.0
**Status**: Production Ready
