// Host Details Page JavaScript

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadHostInfo();
    loadHostPCAPs();
    
    // Set up refresh button
    document.getElementById('refresh-pcaps-btn').addEventListener('click', loadHostPCAPs);
});

async function loadHostInfo() {
    try {
        const response = await fetch(`/api/host/${MAC_ADDRESS}`);
        
        if (!response.ok) {
            showMessage('Host not found', 'error');
            return;
        }
        
        const host = await response.json();
        displayHostInfo(host);
        
    } catch (error) {
        console.error('Error loading host info:', error);
        showMessage('Error loading host information', 'error');
    }
}

function displayHostInfo(host) {
    const container = document.getElementById('host-info');
    
    const activeStatus = host.active ? 
        '<span class="host-status active">Active</span>' : 
        '<span class="host-status inactive">Inactive</span>';
    
    const firstSeen = new Date(host.first_seen * 1000).toLocaleString();
    const lastSeen = new Date(host.last_seen * 1000).toLocaleString();
    
    container.innerHTML = `
        <div class="info-item">
            <div class="info-label">MAC Address</div>
            <div class="info-value">${host.mac}</div>
        </div>
        <div class="info-item">
            <div class="info-label">IP Address</div>
            <div class="info-value">${host.ip || 'Unknown'}</div>
        </div>
        <div class="info-item">
            <div class="info-label">Status</div>
            <div class="info-value">${activeStatus}</div>
        </div>
        <div class="info-item">
            <div class="info-label">Total Packets</div>
            <div class="info-value">${host.packet_count.toLocaleString()}</div>
        </div>
        <div class="info-item">
            <div class="info-label">Outgoing Packets</div>
            <div class="info-value">${host.outgoing_packets.toLocaleString()}</div>
        </div>
        <div class="info-item">
            <div class="info-label">First Seen</div>
            <div class="info-value">${firstSeen}</div>
        </div>
        <div class="info-item">
            <div class="info-label">Last Seen</div>
            <div class="info-value">${lastSeen}</div>
        </div>
    `;
}

async function loadHostPCAPs() {
    try {
        const response = await fetch(`/api/host/${MAC_ADDRESS}/pcaps`);
        const pcaps = await response.json();
        
        displayPCAPs(pcaps);
        
        // Update PCAP count
        document.getElementById('pcap-count').textContent = `${pcaps.length} file${pcaps.length !== 1 ? 's' : ''}`;
        
    } catch (error) {
        console.error('Error loading PCAPs:', error);
        showMessage('Error loading PCAP files', 'error');
    }
}

function displayPCAPs(pcaps) {
    const container = document.getElementById('pcaps-container');
    
    if (pcaps.length === 0) {
        container.innerHTML = '<p class="no-pcaps">No PCAP files available for this host.</p>';
        return;
    }
    
    const pcapList = document.createElement('div');
    pcapList.className = 'pcap-list';
    
    pcaps.forEach(pcap => {
        const pcapItem = createPCAPItem(pcap);
        pcapList.appendChild(pcapItem);
    });
    
    container.innerHTML = '';
    container.appendChild(pcapList);
}

function createPCAPItem(pcap) {
    const item = document.createElement('div');
    item.className = 'pcap-item';
    
    const createdDate = new Date(pcap.created * 1000).toLocaleString();
    const sizeKB = (pcap.size / 1024).toFixed(2);
    
    // Extract host MAC from path for download URL
    const macClean = MAC_ADDRESS.replace(/:/g, '-');
    const downloadPath = `${macClean}/${pcap.filename}`;
    
    item.innerHTML = `
        <div class="pcap-info">
            <div class="pcap-filename">${pcap.filename}</div>
            <div class="pcap-meta">
                Created: ${createdDate} | Size: ${sizeKB} KB
            </div>
        </div>
        <div class="pcap-actions">
            <button class="btn btn-primary btn-small" onclick="downloadPCAP('${downloadPath}')">
                ⬇ Download
            </button>
        </div>
    `;
    
    return item;
}

function downloadPCAP(filepath) {
    window.location.href = `/api/pcap/${filepath}`;
}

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
