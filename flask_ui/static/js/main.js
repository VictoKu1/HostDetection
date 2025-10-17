// Main Dashboard JavaScript

// Global state
let updateInterval;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    updateStatus();
    updateHosts();
    
    // Auto-refresh every 5 seconds
    updateInterval = setInterval(() => {
        updateStatus();
        updateHosts();
    }, 5000);
});

function initializeEventListeners() {
    document.getElementById('start-ap-btn').addEventListener('click', startAP);
    document.getElementById('stop-ap-btn').addEventListener('click', stopAP);
    document.getElementById('start-recording-btn').addEventListener('click', startRecording);
    document.getElementById('stop-recording-btn').addEventListener('click', stopRecording);
    document.getElementById('refresh-hosts-btn').addEventListener('click', updateHosts);
}

// AP Control Functions
async function startAP() {
    try {
        const response = await fetch('/api/ap/start', { method: 'POST' });
        const data = await response.json();
        
        if (data.success) {
            showMessage('Access Point started successfully', 'success');
            updateStatus();
        } else {
            showMessage(data.message || 'Failed to start AP', 'error');
        }
    } catch (error) {
        showMessage('Error starting AP: ' + error.message, 'error');
    }
}

async function stopAP() {
    try {
        const response = await fetch('/api/ap/stop', { method: 'POST' });
        const data = await response.json();
        
        if (data.success) {
            showMessage('Access Point stopped successfully', 'success');
            updateStatus();
        } else {
            showMessage(data.message || 'Failed to stop AP', 'error');
        }
    } catch (error) {
        showMessage('Error stopping AP: ' + error.message, 'error');
    }
}

// Recording Control Functions
async function startRecording() {
    try {
        const response = await fetch('/api/recording/start', { method: 'POST' });
        const data = await response.json();
        
        if (data.success) {
            showMessage('Recording started successfully', 'success');
            updateStatus();
        } else {
            showMessage(data.message || 'Failed to start recording', 'error');
        }
    } catch (error) {
        showMessage('Error starting recording: ' + error.message, 'error');
    }
}

async function stopRecording() {
    try {
        const response = await fetch('/api/recording/stop', { method: 'POST' });
        const data = await response.json();
        
        if (data.success) {
            showMessage('Recording stopped successfully', 'success');
            updateStatus();
        } else {
            showMessage(data.message || 'Failed to stop recording', 'error');
        }
    } catch (error) {
        showMessage('Error stopping recording: ' + error.message, 'error');
    }
}

// Status Update Functions
async function updateStatus() {
    try {
        const response = await fetch('/api/system/status');
        const data = await response.json();
        
        // Update AP status
        updateAPStatus(data.ap);
        
        // Update Recording status
        updateRecordingStatus(data.recording);
        
    } catch (error) {
        console.error('Error updating status:', error);
    }
}

function updateAPStatus(status) {
    const statusText = document.getElementById('ap-status-text');
    const statusDot = document.getElementById('ap-dot');
    const infoBox = document.getElementById('ap-info');
    
    if (status.running) {
        statusText.textContent = 'Active';
        statusDot.classList.remove('inactive');
        statusDot.classList.add('active');
        infoBox.innerHTML = `
            <strong>SSID:</strong> ${status.ssid}<br>
            <strong>Interface:</strong> ${status.interface}<br>
            <strong>IP:</strong> ${status.ip}
        `;
    } else {
        statusText.textContent = 'Inactive';
        statusDot.classList.remove('active');
        statusDot.classList.add('inactive');
        infoBox.innerHTML = '<em>AP is not running</em>';
    }
}

function updateRecordingStatus(status) {
    const statusText = document.getElementById('recording-status-text');
    const statusDot = document.getElementById('recording-dot');
    const infoBox = document.getElementById('recording-info');
    
    if (status.recording) {
        statusText.textContent = 'Recording';
        statusDot.classList.remove('inactive');
        statusDot.classList.add('active');
        infoBox.innerHTML = `
            <strong>Storage:</strong> ${status.storage_path}<br>
            <em>Capturing packets with 12-byte (96-bit) snapshot length</em>
        `;
    } else {
        statusText.textContent = 'Not Recording';
        statusDot.classList.remove('active');
        statusDot.classList.add('inactive');
        infoBox.innerHTML = '<em>Recording is not active</em>';
    }
}

// Hosts Update Functions
async function updateHosts() {
    try {
        const response = await fetch('/api/hosts');
        const hosts = await response.json();
        
        displayHosts(hosts);
        
        // Update host count
        document.getElementById('host-count').textContent = `${hosts.length} host${hosts.length !== 1 ? 's' : ''}`;
        
    } catch (error) {
        console.error('Error updating hosts:', error);
    }
}

function displayHosts(hosts) {
    const container = document.getElementById('hosts-container');
    
    if (hosts.length === 0) {
        container.innerHTML = '<p class="no-hosts">No hosts detected yet. Start the AP and recording to begin monitoring.</p>';
        return;
    }
    
    container.innerHTML = hosts.map(host => createHostCard(host)).join('');
}

function createHostCard(host) {
    const activeClass = host.active ? 'active' : 'inactive';
    const statusClass = host.active ? 'active' : 'inactive';
    const statusText = host.active ? 'Active' : 'Inactive';
    const ipText = host.ip || 'Unknown';
    
    return `
        <div class="host-card ${activeClass}" onclick="window.location.href='/host/${host.mac}'">
            <div class="host-mac">${host.mac}</div>
            <div class="host-ip">IP: ${ipText}</div>
            <div class="host-status ${statusClass}">${statusText}</div>
            <div class="host-stats">
                <div class="stat-item">
                    <div class="stat-value">${host.packet_count}</div>
                    <div class="stat-label">Total Packets</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">${host.outgoing_packets}</div>
                    <div class="stat-label">Outgoing</div>
                </div>
            </div>
        </div>
    `;
}

// Message Functions
function showMessage(message, type = 'info') {
    const container = document.getElementById('message-container');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    messageDiv.textContent = message;
    
    container.appendChild(messageDiv);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        messageDiv.classList.add('removing');
        setTimeout(() => {
            container.removeChild(messageDiv);
        }, 300);
    }, 5000);
}

// Format time ago
function formatTimeAgo(timestamp) {
    const now = Date.now() / 1000;
    const diff = now - timestamp;
    
    if (diff < 60) return 'Just now';
    if (diff < 3600) return `${Math.floor(diff / 60)} minutes ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)} hours ago`;
    return `${Math.floor(diff / 86400)} days ago`;
}
