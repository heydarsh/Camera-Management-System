// User Dashboard JavaScript

const API_BASE = '/api';
let currentUser = null;
let cameras = [];
let currentRecordingCameraId = null;
let recordingId = null;
let recordingModal = null;
let recordingStartTime = null;
let recordingTimerInterval = null;
let mediaRecorder = null;
let recordedChunks = [];

// Utility function to format date in India Standard Time (IST - UTC+5:30)
function formatDateIST(date) {
    if (!date) return '-';
    const istDate = new Date(date.toLocaleString('en-US', { timeZone: 'Asia/Kolkata' }));
    return istDate.toLocaleString('en-IN', { 
        year: 'numeric', 
        month: '2-digit', 
        day: '2-digit', 
        hour: '2-digit', 
        minute: '2-digit', 
        second: '2-digit',
        hour12: true
    });
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    const token = localStorage.getItem('token');
    if (!token) {
        window.location.href = '/';
        return;
    }

    // Initialize Bootstrap Modal
    try {
        const modalElement = document.getElementById('recordingModal');
        if (modalElement) {
            recordingModal = new bootstrap.Modal(modalElement);
        }
    } catch (error) {
        console.error('Error initializing modal:', error);
    }

    currentUser = JSON.parse(localStorage.getItem('user'));
    if (document.getElementById('userName')) {
        document.getElementById('userName').textContent = currentUser.full_name || currentUser.username;
    }

    loadCameras();
    loadRecordings();
    setInterval(loadRecordings, 5000); // Refresh recordings every 5 seconds
});

// Load cameras
async function loadCameras() {
    const token = localStorage.getItem('token');
    try {
        const response = await fetch(`${API_BASE}/cameras/`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        cameras = await response.json();

        const container = document.getElementById('camerasContainer');
        
        if (!cameras || cameras.length === 0) {
            container.innerHTML = `
                <div class="alert alert-info w-100" role="alert">
                    <h4 class="alert-heading">No Cameras Available</h4>
                    <p>Please ask an administrator to add a camera. Contact admin with the RTSP URL of your camera.</p>
                    <p class="mb-0">
                        <strong>RTSP URL Example:</strong><br>
                        rtsp://camera-ip:554/stream<br>
                        or<br>
                        rtsp://wowzaec2demo.streamlock.net/vod/mp4:BigBuckBunny_115k.mov
                    </p>
                </div>
            `;
            return;
        }
        
        container.innerHTML = cameras.map(camera => `
            <div class="camera-card">
                <div class="camera-display">
                    <span><i class="bi bi-camera-video" style="font-size: 2rem;"></i></span>
                </div>
                <div class="recording-controls">
                    <button class="btn btn-sm btn-primary" onclick="viewCamera(${camera.id})" style="cursor: pointer; flex: 1; font-weight: 500;">
                        <i class="bi bi-play-circle"></i> View Stream
                    </button>
                    <button class="btn btn-sm btn-danger" onclick="openRecordingModal(${camera.id})" style="cursor: pointer; flex: 1; font-weight: 500;">
                        <i class="bi bi-record2-fill"></i> Record Video
                    </button>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading cameras:', error);
        const container = document.getElementById('camerasContainer');
        container.innerHTML = `<div class="alert alert-danger w-100">Error loading cameras. Please refresh the page.</div>`;
    }
}

// Load user's recordings
async function loadRecordings() {
    const token = localStorage.getItem('token');
    try {
        const response = await fetch(`${API_BASE}/recordings/`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const recordings = await response.json();

        const tbody = document.getElementById('recordingsList');
        if (recordings.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted py-4">No recordings yet</td></tr>';
            return;
        }

        tbody.innerHTML = recordings.map(rec => {
            const startTime = new Date(rec.start_time);
            
            // Determine end time - use end_time if available
            let endTime = null;
            let durationText = 'N/A';
            
            if (rec.end_time) {
                endTime = new Date(rec.end_time);
                // Use duration from database
                if (rec.duration) {
                    durationText = Math.round(rec.duration) + 's';
                } else {
                    const durationSeconds = Math.round((endTime - startTime) / 1000);
                    durationText = durationSeconds + 's';
                }
            }
            
            const camera = cameras.find(c => c.id === rec.camera_id);

            return `
                <tr>
                    <td>${camera?.name || 'Unknown'}</td>
                    <td>${formatDateIST(startTime)}</td>
                    <td>${endTime ? formatDateIST(endTime) : '-'}</td>
                    <td><strong>${durationText}</strong></td>
                    <td>${rec.file_size ? (rec.file_size / 1024 / 1024).toFixed(2) + ' MB' : '-'}</td>
                    <td>
                        <span class="badge badge-${rec.status}">
                            ${rec.status}
                        </span>
                    </td>
                    <td>
                        ${rec.status === 'completed' ? `
                            <button class="btn btn-sm btn-info" onclick="playRecording(${rec.id})">
                                <i class="bi bi-play"></i>
                            </button>
                            <a class="btn btn-sm btn-success" href="${API_BASE}/recordings/${rec.id}/download">
                                <i class="bi bi-download"></i>
                            </a>
                        ` : ''}
                        <button class="btn btn-sm btn-danger" onclick="deleteRecording(${rec.id})">
                            <i class="bi bi-trash"></i>
                        </button>
                    </td>
                </tr>
            `;
        }).join('');
    } catch (error) {
        console.error('Error loading recordings:', error);
    }
}

// Open recording modal
function openRecordingModal(cameraId) {
    try {
        const camera = cameras.find(c => c.id === cameraId);
        currentRecordingCameraId = cameraId;
        recordingId = null;

        document.getElementById('recordingModalTitle').textContent = `Record ${camera?.name || 'Camera'}`;
        document.getElementById('recordingStatus').innerHTML = '';
        document.getElementById('startRecordingBtn').style.display = 'block';
        document.getElementById('stopRecordingBtn').style.display = 'none';

        // Show modal
        if (recordingModal) {
            recordingModal.show();
        } else {
            // Fallback: try to show modal directly
            const modalElement = document.getElementById('recordingModal');
            const modal = new bootstrap.Modal(modalElement);
            modal.show();
        }
    } catch (error) {
        console.error('Error opening recording modal:', error);
        alert('Unable to open recording dialog. Please check browser console for details.');
    }
}

// Start recording
async function startRecording() {
    const token = localStorage.getItem('token');
    try {
        document.getElementById('startRecordingBtn').disabled = true;
        document.getElementById('recordingStatus').innerHTML = `
            <div class="alert alert-info">
                <span class="spinner-border spinner-border-sm me-2"></span>
                Starting recording...
            </div>
        `;

        const response = await fetch(
            `${API_BASE}/recordings/${currentRecordingCameraId}/start`,
            {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${token}` }
            }
        );

        if (response.ok) {
            const data = await response.json();
            recordingId = data.recording_id;  // Use the actual recording ID from API

            document.getElementById('startRecordingBtn').style.display = 'none';
            document.getElementById('stopRecordingBtn').style.display = 'block';
            document.getElementById('recordingStatus').innerHTML = `
                <div class="alert alert-success">
                    <span class="recording-indicator"></span>
                    <strong>Recording started!</strong><br>
                    <small>Click "Stop Recording" to finish</small>
                </div>
            `;

            // Auto-refresh recordings
            setTimeout(loadRecordings, 1000);
        } else {
            const error = await response.json();
            document.getElementById('recordingStatus').innerHTML = `
                <div class="alert alert-danger">Error: ${error.detail || 'Failed to start recording'}</div>
            `;
            document.getElementById('startRecordingBtn').disabled = false;
        }
    } catch (error) {
        console.error('Error starting recording:', error);
        document.getElementById('recordingStatus').innerHTML = `
            <div class="alert alert-danger">Error: ${error.message}</div>
        `;
        document.getElementById('startRecordingBtn').disabled = false;
    }
}

// Stop recording
async function stopRecording() {
    const token = localStorage.getItem('token');
    try {
        // Check if we have an active recording ID
        if (!recordingId) {
            document.getElementById('recordingStatus').innerHTML = `
                <div class="alert alert-danger">
                    Error: No active recording found
                </div>
            `;
            return;
        }

        document.getElementById('stopRecordingBtn').disabled = true;
        document.getElementById('recordingStatus').innerHTML = `
            <div class="alert alert-info">
                <span class="spinner-border spinner-border-sm me-2"></span>
                Saving recording...
            </div>
        `;

        const response = await fetch(
            `${API_BASE}/recordings/${recordingId}/stop`,
            {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${token}` }
            }
        );

        if (response.ok) {
            const data = await response.json();
            document.getElementById('startRecordingBtn').style.display = 'block';
            document.getElementById('stopRecordingBtn').style.display = 'none';
            
            const fileSize = (data.file_size / (1024*1024)).toFixed(2) || 'unknown';
            const duration = data.duration ? Math.round(data.duration) : 'calculating...';
            
            document.getElementById('recordingStatus').innerHTML = `
                <div class="alert alert-success">
                    <strong>Recording saved!</strong><br>
                    <small><strong>File:</strong> ${fileSize} MB | <strong>Duration:</strong> ${duration}s</small>
                </div>
            `;

            recordingId = null;
            // Keep modal open for additional recordings, just refresh the list
            loadRecordings();
        } else {
            const error = await response.json();
            document.getElementById('recordingStatus').innerHTML = `
                <div class="alert alert-danger">Error: ${error.detail || 'Failed to stop recording'}</div>
            `;
            document.getElementById('stopRecordingBtn').disabled = false;
        }
    } catch (error) {
        console.error('Error stopping recording:', error);
        document.getElementById('recordingStatus').innerHTML = `
            <div class="alert alert-danger">Error: ${error.message}</div>
        `;
        document.getElementById('stopRecordingBtn').disabled = false;
    }
}

// Delete recording
async function deleteRecording(recordingId) {
    if (!confirm('Are you sure you want to delete this recording?')) return;

    const token = localStorage.getItem('token');
    
    // Show deleting feedback
    const btn = event.target.closest('button');
    const originalHTML = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Deleting...';
    
    try {
        const response = await fetch(`${API_BASE}/recordings/${recordingId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });

        if (response.ok) {
            // Reload recordings immediately
            await loadRecordings();
        } else {
            alert('Failed to delete recording');
            btn.disabled = false;
            btn.innerHTML = originalHTML;
        }
    } catch (error) {
        console.error('Error deleting recording:', error);
        alert('Error deleting recording');
        btn.disabled = false;
        btn.innerHTML = originalHTML;
    }
}

// View camera (placeholder)
function viewCamera(cameraId) {
    const camera = cameras.find(c => c.id === cameraId);
    if (!camera) {
        alert('Camera not found');
        return;
    }
    
    const token = localStorage.getItem('token');
    
    // Create stream modal
    const html = `
        <div class="modal fade" id="streamModal" tabindex="-1" style="z-index: 1050;">
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header" style="background: linear-gradient(135deg, #5b21b6 0%, #7c3aed 100%); color: white;">
                        <h5 class="modal-title" style="color: white; font-weight: 700;">${camera.name} - Live Stream</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" style="filter: brightness(0) invert(1);"></button>
                    </div>
                    <div class="modal-body" style="padding: 1rem; background: #000;">
                        <img id="streamImage" src="/api/streams/${cameraId}" alt="Live Stream" style="width: 100%; height: auto; border-radius: 8px; max-height: 600px; object-fit: contain;">
                        <div id="streamLoading" style="text-align: center; color: #fff; padding: 2rem;">
                            <div class="spinner-border" style="color: #7c3aed;" role="status">
                                <span class="visually-hidden">Loading stream...</span>
                            </div>
                            <p style="margin-top: 1rem;">Loading live stream...</p>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Remove any existing modal
    let existingModal = document.getElementById('streamModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    // Add modal to body
    document.body.insertAdjacentHTML('beforeend', html);
    
    // Show modal
    const modal = new bootstrap.Modal(document.getElementById('streamModal'));
    modal.show();
    
    // Start the stream on the server
    fetch(`${API_BASE}/streams/${cameraId}/start`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
    }).then(response => {
        if (response.ok) {
            // Stream started - image will load from MJPEG endpoint
            setTimeout(() => {
                document.getElementById('streamLoading').style.display = 'none';
            }, 1000);
        } else {
            document.getElementById('streamLoading').innerHTML = '<p style="color: red;">Failed to start stream</p>';
        }
    }).catch(error => {
        console.error('Error starting stream:', error);
        document.getElementById('streamLoading').innerHTML = '<p style="color: red;">Error: ' + error.message + '</p>';
    });
}

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = '/';
}

// Webcam Functions
function viewWebcam() {
    // Open modal
    const modal = new bootstrap.Modal(document.getElementById('webcamStreamModal'));
    modal.show();

    // Request camera access
    navigator.mediaDevices.getUserMedia({ 
        video: { width: { ideal: 1280 }, height: { ideal: 720 } },
        audio: false 
    })
    .then(stream => {
        const video = document.getElementById('webcamVideoStream');
        video.srcObject = stream;
        video.play();
        
        // Hide loading and show video
        document.getElementById('webcamLoading').style.display = 'none';
        video.style.display = 'block';
        
        console.log('Camera stream started successfully');
    })
    .catch(error => {
        console.error('Camera access error:', error);
        document.getElementById('webcamLoading').innerHTML = `
            <div style="color: #dc2626; text-align: center;">
                <i class="bi bi-exclamation-circle" style="font-size: 2rem;"></i><br>
                <strong>Camera Access Denied</strong><br>
                <small>Please allow camera access in your browser settings</small>
            </div>
        `;
    });
}

function openWebcamRecordingModal() {
    const modal = new bootstrap.Modal(document.getElementById('webcamRecordingModal'));
    
    try {
        currentRecordingCameraId = 2; // Laptop Webcam ID
        
        // Show buttons
        document.getElementById('startWebcamRecordingBtn').style.display = 'block';
        document.getElementById('stopWebcamRecordingBtn').style.display = 'none';
        document.getElementById('webcamRecordingStatus').innerHTML = '';
        
        modal.show();
        
        // Request camera access and display preview
        navigator.mediaDevices.getUserMedia({ 
            video: { width: { ideal: 1280 }, height: { ideal: 720 } },
            audio: true
        })
        .then(stream => {
            const video = document.getElementById('webcamRecordingPreviewVideo');
            if (video) {
                video.srcObject = stream;
                video.play();
            }
            
            // Store stream for recording
            window.currentWebcamStream = stream;
            console.log('Camera preview started for recording');
        })
        .catch(error => {
            console.error('Camera access error:', error);
            document.getElementById('webcamRecordingStatus').innerHTML = `
                <div style="background: #fee2e2; border: 1px solid #fca5a5; border-radius: 8px; padding: 1rem; color: #991b1b;">
                    <i class="bi bi-exclamation-circle"></i> <strong>Camera Access Denied</strong><br>
                    <small>Please allow camera access in your browser settings</small>
                </div>
            `;
        });
    } catch (error) {
        console.error('Error opening webcam recording modal:', error);
        alert('Failed to open recording dialog: ' + error.message);
    }
}

function startWebcamRecording() {
    const token = localStorage.getItem('token');
    const btn = document.getElementById('startWebcamRecordingBtn');
    const video = document.getElementById('webcamRecordingPreviewVideo');
    
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Starting recording...';
    
    // Get the stream from the video element
    const stream = video.srcObject;
    if (!stream) {
        alert('Camera stream not active. Please try again.');
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-record2"></i> Start Recording';
        return;
    }
    
    // Create MediaRecorder with browser codec
    recordedChunks = [];
    const options = { mimeType: 'video/webm;codecs=vp9' };
    
    // Fallback to vp8 if vp9 not supported
    if (!MediaRecorder.isTypeSupported(options.mimeType)) {
        options.mimeType = 'video/webm;codecs=vp8';
    }
    
    // Further fallback
    if (!MediaRecorder.isTypeSupported(options.mimeType)) {
        options.mimeType = 'video/webm';
    }
    
    try {
        mediaRecorder = new MediaRecorder(stream, options);
        
        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                recordedChunks.push(event.data);
            }
        };
        
        mediaRecorder.onstart = () => {
            recordingStartTime = Date.now();
            startRecordingTimer();
            
            document.getElementById('startWebcamRecordingBtn').style.display = 'none';
            document.getElementById('stopWebcamRecordingBtn').style.display = 'block';
            document.getElementById('recordingTimerContainer').style.display = 'block';
            
            document.getElementById('webcamRecordingStatus').innerHTML = `
                <div style="background: #dcfce7; border: 1px solid #86efac; border-radius: 8px; padding: 1rem; color: #166534;">
                    <i class="bi bi-check-circle"></i> <strong>Recording started!</strong><br>
                    <small>Click "Stop Recording" to finish</small>
                </div>
            `;
            
            setTimeout(() => {
                btn.disabled = false;
                btn.innerHTML = '<i class="bi bi-record2"></i> Start Recording';
            }, 500);
        };
        
        mediaRecorder.start();
    } catch (error) {
        console.error('Error starting MediaRecorder:', error);
        alert('Error: ' + error.message);
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-record2"></i> Start Recording';
    }
}

function startRecordingTimer() {
    if (recordingTimerInterval) {
        clearInterval(recordingTimerInterval);
    }
    
    recordingTimerInterval = setInterval(() => {
        if (recordingStartTime) {
            const elapsed = Math.floor((Date.now() - recordingStartTime) / 1000);
            const hours = Math.floor(elapsed / 3600);
            const minutes = Math.floor((elapsed % 3600) / 60);
            const seconds = elapsed % 60;
            
            const timeString = `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
            document.getElementById('recordingTimer').textContent = timeString;
        }
    }, 100);
}

function stopWebcamRecording() {
    const token = localStorage.getItem('token');
    const btn = document.getElementById('stopWebcamRecordingBtn');
    
    // Stop the timer
    if (recordingTimerInterval) {
        clearInterval(recordingTimerInterval);
        recordingTimerInterval = null;
    }
    recordingStartTime = null;
    
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Saving...';
    
    if (!mediaRecorder) {
        alert('No recording in progress');
        btn.disabled = false;
        btn.innerHTML = '<span class="recording-indicator"></span> Stop Recording';
        return;
    }
    
    mediaRecorder.onstop = async () => {
        try {
            // Create blob from recorded chunks (INSTANT)
            const mimeType = mediaRecorder.mimeType || 'video/webm';
            const blob = new Blob(recordedChunks, { type: mimeType });
            const fileSize = blob.size;
            const duration = (Date.now() - (recordingStartTime || Date.now())) / 1000;
            
            document.getElementById('recordingTimerContainer').style.display = 'none';
            document.getElementById('webcamRecordingStatus').innerHTML = `
                <div style="background: #dcfce7; border: 1px solid #86efac; border-radius: 8px; padding: 1.5rem; color: #166534;">
                    <i class="bi bi-check-circle" style="font-size: 1.5rem;"></i> <strong>Recording saved!</strong><br>
                    <small><strong>File:</strong> ${(fileSize / (1024 * 1024)).toFixed(2)} MB | <strong>Duration:</strong> ${duration.toFixed(1)}s</small>
                </div>
            `;
            
            // Upload blob to server
            const formData = new FormData();
            formData.append('file', blob, `webcam_${Date.now()}.webm`);
            
            const uploadResponse = await fetch('/api/recordings/upload', {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${token}` },
                body: formData
            });
            
            if (!uploadResponse.ok) {
                throw new Error('Failed to upload recording');
            }
            
            // Toggle buttons
            document.getElementById('stopWebcamRecordingBtn').style.display = 'none';
            document.getElementById('startWebcamRecordingBtn').style.display = 'block';
            document.getElementById('startWebcamRecordingBtn').disabled = false;
            btn.disabled = false;
            btn.innerHTML = '<span class="recording-indicator"></span> Stop Recording';
            
            // Auto-close modal and refresh
            setTimeout(() => {
                const modal = bootstrap.Modal.getInstance(document.getElementById('webcamRecordingModal'));
                modal.hide();
                loadRecordings();
            }, 2500);
        } catch (error) {
            console.error('Error saving recording:', error);
            alert('Error: ' + error.message);
            btn.disabled = false;
            btn.innerHTML = '<span class="recording-indicator"></span> Stop Recording';
        }
    };
    
    mediaRecorder.stop();
}

async function playRecording(recordingId) {
    const token = localStorage.getItem('token');
    try {
        // Fetch recording details
        const response = await fetch(`${API_BASE}/recordings/${recordingId}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const recording = await response.json();
        
        // Set video source and title
        const videoPlayer = document.getElementById('videoPlayer');
        const videoTitle = document.getElementById('videoPlayerTitle');
        const playerInfo = document.getElementById('playerInfo');
        const modalElement = document.getElementById('videoPlayerModal');
        
        // Get camera name
        const cameraResponse = await fetch(`${API_BASE}/cameras/${recording.camera_id}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const camera = await cameraResponse.json();
        
        // Set video source
        videoPlayer.src = `${API_BASE}/recordings/${recordingId}/download`;
        videoTitle.textContent = `${camera.name} - ${recording.filename}`;
        
        const startTime = new Date(recording.start_time);
        
        // Function to update info with actual video duration from timeline
        const updatePlayerInfo = () => {
            const actualDuration = !isNaN(videoPlayer.duration) ? Math.round(videoPlayer.duration) : 0;
            const displayDuration = actualDuration > 0 ? actualDuration : (recording.duration ? Math.round(recording.duration) : '(Loading...)');
            
            playerInfo.innerHTML = `
                <strong>Recording Info:</strong><br>
                <small>
                    Camera: ${camera.name}<br>
                    Start: ${formatDateIST(startTime)}<br>
                    <strong>Duration: ${displayDuration}s</strong> | Size: ${(recording.file_size / 1024 / 1024).toFixed(2)} MB<br>
                    Status: <span class="badge badge-${recording.status}">${recording.status}</span>
                </small>
            `;
        };
        
        // Initial display with database duration if available
        updatePlayerInfo();
        
        // Update when video metadata loads
        videoPlayer.addEventListener('loadedmetadata', updatePlayerInfo);
        
        // Fallback: update after a delay if metadata doesn't load
        setTimeout(() => {
            if (isNaN(videoPlayer.duration)) {
                // Try once more
                updatePlayerInfo();
            }
        }, 2000);
        
        // Show modal and set focus after it's fully shown
        const modal = new bootstrap.Modal(modalElement);
        modalElement.addEventListener('shown.bs.modal', () => {
            videoPlayer.focus();
        }, { once: true });
        modal.show();
    } catch (error) {
        console.error('Error playing recording:', error);
        alert('Error loading recording. Please try again.');
    }
}
