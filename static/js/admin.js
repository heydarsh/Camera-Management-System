// Admin Dashboard JavaScript

const API_BASE = '/api';
let currentUser = null;
let userModal = null;
let cameraModal = null;

// Utility function to format date in IST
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

    userModal = new bootstrap.Modal(document.getElementById('userModal'));
    cameraModal = new bootstrap.Modal(document.getElementById('cameraModal'));

    currentUser = JSON.parse(localStorage.getItem('user'));
    document.getElementById('userName').textContent = currentUser.full_name || currentUser.username;

    loadDashboard();
});

// Show section
function showSection(section) {
    document.querySelectorAll('.section').forEach(el => el.style.display = 'none');
    document.getElementById(section).style.display = 'block';

    document.querySelectorAll('.nav-link').forEach(el => el.classList.remove('active'));
    event.target.closest('.nav-link').classList.add('active');

    if (section === 'users') loadUsers();
    else if (section === 'cameras') loadCameras();
    else if (section === 'recordings') {
        loadCameras();
        loadRecordings();
    }
}

// Load dashboard stats
async function loadDashboard() {
    const token = localStorage.getItem('token');
    try {
        const [users, cameras, recordings] = await Promise.all([
            fetch(`${API_BASE}/users/`, { headers: { 'Authorization': `Bearer ${token}` } }).then(r => r.json()),
            fetch(`${API_BASE}/cameras/`, { headers: { 'Authorization': `Bearer ${token}` } }).then(r => r.json()),
            fetch(`${API_BASE}/recordings/`, { headers: { 'Authorization': `Bearer ${token}` } }).then(r => r.json())
        ]);

        document.getElementById('totalUsers').textContent = users.length;
        document.getElementById('totalCameras').textContent = cameras.length;
        document.getElementById('totalRecordings').textContent = recordings.length;
        document.getElementById('activeCameras').textContent = cameras.filter(c => c.is_active).length;
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// Load users
async function loadUsers() {
    const token = localStorage.getItem('token');
    try {
        const response = await fetch(`${API_BASE}/users/`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const users = await response.json();

        const tbody = document.getElementById('usersList');
        tbody.innerHTML = users.map(user => `
            <tr>
                <td><strong>${user.username}</strong></td>
                <td>${user.email}</td>
                <td>${user.full_name || '-'}</td>
                <td><span class="badge badge-${user.role}">${user.role}</span></td>
                <td>
                    <span class="badge ${user.is_active ? 'bg-success' : 'bg-danger'}">
                        ${user.is_active ? 'Active' : 'Inactive'}
                    </span>
                </td>
                <td>${new Date(user.created_at).toLocaleDateString()}</td>
                <td>
                    <button class="btn btn-sm btn-warning" onclick="editUser(${user.id})">
                        <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-sm btn-danger" onclick="deleteUser(${user.id})">
                        <i class="bi bi-trash"></i>
                    </button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading users:', error);
    }
}

// Load cameras
async function loadCameras() {
    const token = localStorage.getItem('token');
    try {
        const response = await fetch(`${API_BASE}/cameras/`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const cameras = await response.json();

        // Update filter
        const filterSelect = document.getElementById('recordingsCameraFilter');
        const currentValue = filterSelect.value;
        filterSelect.innerHTML = '<option value="">All Cameras</option>' +
            cameras.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
        filterSelect.value = currentValue;

        // Update table
        const tbody = document.getElementById('camerasList');
        tbody.innerHTML = cameras.map(camera => `
            <tr>
                <td><strong>${camera.name}</strong></td>
                <td>${camera.location || '-'}</td>
                <td><small>${camera.rtsp_url}</small></td>
                <td>
                    <span class="badge ${camera.is_active ? 'bg-success' : 'bg-danger'}">
                        ${camera.is_active ? 'Active' : 'Inactive'}
                    </span>
                </td>
                <td>${new Date(camera.created_at).toLocaleDateString()}</td>
                <td>
                    <button class="btn btn-sm btn-warning" onclick="editCamera(${camera.id})">
                        <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-sm btn-danger" onclick="deleteCamera(${camera.id})">
                        <i class="bi bi-trash"></i>
                    </button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading cameras:', error);
    }
}

// Load recordings
async function loadRecordings() {
    const token = localStorage.getItem('token');
    const cameraId = document.getElementById('recordingsCameraFilter').value;
    const url = cameraId ? `${API_BASE}/recordings/?camera_id=${cameraId}` : `${API_BASE}/recordings/`;

    try {
        const response = await fetch(url, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const recordings = await response.json();

        const tbody = document.getElementById('recordingsList');
        tbody.innerHTML = recordings.map(rec => {
            let durationText = '-';
            if (rec.duration) {
                durationText = Math.round(rec.duration) + 's';
            } else if (rec.start_time && rec.end_time) {
                const startTime = new Date(rec.start_time).getTime();
                const endTime = new Date(rec.end_time).getTime();
                const durationSeconds = Math.round((endTime - startTime) / 1000);
                durationText = durationSeconds + 's';
            }
            return `
            <tr>
                <td>${rec.camera_id}</td>
                <td>${rec.user_id}</td>
                <td>${rec.filename}</td>
                <td>${formatDateIST(new Date(rec.start_time))}</td>
                <td>${rec.end_time ? formatDateIST(new Date(rec.end_time)) : '-'}</td>
                <td><strong>${durationText}</strong></td>
                <td>${rec.file_size ? (rec.file_size / 1024 / 1024).toFixed(2) + ' MB' : '-'}</td>
                <td><span class="badge badge-${rec.status}">${rec.status}</span></td>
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

// User management functions
function openAddUserModal() {
    document.getElementById('userForm').reset();
    document.getElementById('userModalTitle').textContent = 'Add User';
    userModal.show();
}

async function saveUser() {
    const token = localStorage.getItem('token');
    const userData = {
        username: document.getElementById('userUsername').value,
        email: document.getElementById('userEmail').value,
        password: document.getElementById('userPassword').value,
        full_name: document.getElementById('userFullName').value
    };

    try {
        const response = await fetch(`${API_BASE}/users/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(userData)
        });

        if (response.ok) {
            userModal.hide();
            loadUsers();
            alert('User created successfully!');
        } else {
            const error = await response.json();
            alert('Error: ' + error.detail);
        }
    } catch (error) {
        console.error('Error saving user:', error);
    }
}

async function deleteUser(userId) {
    if (!confirm('Are you sure you want to delete this user?')) return;

    const token = localStorage.getItem('token');
    try {
        await fetch(`${API_BASE}/users/${userId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        loadUsers();
    } catch (error) {
        console.error('Error deleting user:', error);
    }
}

// Camera management functions
function openAddCameraModal() {
    document.getElementById('cameraForm').reset();
    cameraModal.show();
}

async function saveCamera() {
    const token = localStorage.getItem('token');
    const cameraData = {
        name: document.getElementById('cameraName').value,
        location: document.getElementById('cameraLocation').value,
        rtsp_url: document.getElementById('cameraRtsp').value
    };

    try {
        const response = await fetch(`${API_BASE}/cameras/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(cameraData)
        });

        if (response.ok) {
            cameraModal.hide();
            loadCameras();
            alert('Camera added successfully!');
        } else {
            const error = await response.json();
            alert('Error: ' + error.detail);
        }
    } catch (error) {
        console.error('Error saving camera:', error);
    }
}

async function deleteCamera(cameraId) {
    if (!confirm('Are you sure you want to delete this camera?')) return;

    const token = localStorage.getItem('token');
    try {
        await fetch(`${API_BASE}/cameras/${cameraId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        loadCameras();
    } catch (error) {
        console.error('Error deleting camera:', error);
    }
}

// Recording management functions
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
        const endTime = recording.end_time ? new Date(recording.end_time) : null;
        
        // Calculate duration - use database duration if available, otherwise calculate from timestamps
        let durationSeconds = 0;
        if (recording.duration) {
            durationSeconds = Math.round(recording.duration);
        } else if (endTime) {
            durationSeconds = Math.round((endTime - startTime) / 1000);
        }
        
        playerInfo.innerHTML = `
            <strong>Recording Info:</strong><br>
            <small>
                Camera: ${camera.name}<br>
                Start: ${formatDateIST(startTime)}<br>
                ${endTime ? `End: ${formatDateIST(endTime)}<br>` : ''}
                <strong>Duration: ${durationSeconds}s</strong> | Size: ${(recording.file_size / 1024 / 1024).toFixed(2)} MB<br>
                Status: <span class="badge badge-${recording.status}">${recording.status}</span>
            </small>
        `;
        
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

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = '/';
}
