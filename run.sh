#!/bin/bash

echo ""
echo "========================================"
echo "Camera Management System - Startup"
echo "========================================"
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install requirements
echo ""
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Check if FFmpeg is installed
if ! command -v ffmpeg &> /dev/null; then
    echo ""
    echo "WARNING: FFmpeg not found!"
    echo "Please install FFmpeg:"
    echo "  macOS: brew install ffmpeg"
    echo "  Linux: sudo apt-get install ffmpeg"
    echo ""
fi

# Create recordings directory
mkdir -p recordings

# Run the application
echo ""
echo "========================================"
echo "Starting Server..."
echo "========================================"
echo ""
echo "Application running at: http://localhost:8000"
echo "Default Admin: admin / admin123"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

uvicorn main:app --reload --host 0.0.0.0 --port 8000
