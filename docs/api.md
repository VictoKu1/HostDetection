# API Documentation

## Overview

The HostDetection system provides a RESTful API for controlling the access point, managing traffic recording, and accessing captured data.

## Base URL

```
http://<raspberry-pi-ip>:5000
```

## API Endpoints

### Access Point Management

#### Start Access Point

**Endpoint:** `POST /api/ap/start`

**Description:** Starts the WiFi access point.

**Response:**
```json
{
  "success": true,
  "message": "AP started successfully"
}
```

**Error Response:**
```json
{
  "success": false,
  "message": "Error message"
}
```

**Example:**
```bash
curl -X POST http://192.168.1.100:5000/api/ap/start
```

---

#### Stop Access Point

**Endpoint:** `POST /api/ap/stop`

**Description:** Stops the WiFi access point.

**Response:**
```json
{
  "success": true,
  "message": "AP stopped successfully"
}
```

**Example:**
```bash
curl -X POST http://192.168.1.100:5000/api/ap/stop
```

---

#### Get AP Status

**Endpoint:** `GET /api/ap/status`

**Description:** Retrieves the current status of the access point.

**Response:**
```json
{
  "running": true,
  "ssid": "HostDetection-AP",
  "interface": "wlan0",
  "ip": "192.168.10.1"
}
```

**Example:**
```bash
curl http://192.168.1.100:5000/api/ap/status
```

---

### Traffic Recording

#### Start Recording

**Endpoint:** `POST /api/recording/start`

**Description:** Starts capturing network traffic.

**Response:**
```json
{
  "success": true,
  "message": "Recording started successfully"
}
```

**Example:**
```bash
curl -X POST http://192.168.1.100:5000/api/recording/start
```

---

#### Stop Recording

**Endpoint:** `POST /api/recording/stop`

**Description:** Stops capturing network traffic.

**Response:**
```json
{
  "success": true,
  "message": "Recording stopped successfully"
}
```

**Example:**
```bash
curl -X POST http://192.168.1.100:5000/api/recording/stop
```

---

#### Get Recording Status

**Endpoint:** `GET /api/recording/status`

**Description:** Retrieves the current recording status.

**Response:**
```json
{
  "recording": true,
  "storage_path": "/path/to/pcap_storage"
}
```

**Example:**
```bash
curl http://192.168.1.100:5000/api/recording/status
```

---

### Host Management

#### List All Hosts

**Endpoint:** `GET /api/hosts`

**Description:** Retrieves a list of all detected hosts with outgoing traffic.

**Response:**
```json
[
  {
    "mac": "aa:bb:cc:dd:ee:ff",
    "ip": "192.168.10.15",
    "first_seen": 1634567890.123,
    "last_seen": 1634567900.456,
    "packet_count": 1523,
    "outgoing_packets": 756,
    "active": true
  },
  {
    "mac": "11:22:33:44:55:66",
    "ip": "192.168.10.20",
    "first_seen": 1634567800.789,
    "last_seen": 1634567850.012,
    "packet_count": 892,
    "outgoing_packets": 445,
    "active": false
  }
]
```

**Example:**
```bash
curl http://192.168.1.100:5000/api/hosts
```

---

#### Get Host Details

**Endpoint:** `GET /api/host/<mac_address>`

**Description:** Retrieves detailed information for a specific host.

**Parameters:**
- `mac_address` (path): MAC address of the host (e.g., `aa:bb:cc:dd:ee:ff`)

**Response:**
```json
{
  "mac": "aa:bb:cc:dd:ee:ff",
  "ip": "192.168.10.15",
  "first_seen": 1634567890.123,
  "last_seen": 1634567900.456,
  "packet_count": 1523,
  "outgoing_packets": 756,
  "active": true
}
```

**Error Response (404):**
```json
{
  "error": "Host not found"
}
```

**Example:**
```bash
curl http://192.168.1.100:5000/api/host/aa:bb:cc:dd:ee:ff
```

---

#### Get Host PCAP Files

**Endpoint:** `GET /api/host/<mac_address>/pcaps`

**Description:** Retrieves a list of PCAP files captured for a specific host.

**Parameters:**
- `mac_address` (path): MAC address of the host

**Response:**
```json
[
  {
    "filename": "capture_20231018_143025.pcap",
    "path": "/path/to/pcap_storage/aa-bb-cc-dd-ee-ff/capture_20231018_143025.pcap",
    "size": 51200,
    "created": 1634567825.0
  },
  {
    "filename": "capture_20231018_143125.pcap",
    "path": "/path/to/pcap_storage/aa-bb-cc-dd-ee-ff/capture_20231018_143125.pcap",
    "size": 48640,
    "created": 1634567885.0
  }
]
```

**Example:**
```bash
curl http://192.168.1.100:5000/api/host/aa:bb:cc:dd:ee:ff/pcaps
```

---

#### Download PCAP File

**Endpoint:** `GET /api/pcap/<path:filename>`

**Description:** Downloads a specific PCAP file.

**Parameters:**
- `filename` (path): Path to the PCAP file relative to storage directory (e.g., `aa-bb-cc-dd-ee-ff/capture_20231018_143025.pcap`)

**Response:** Binary PCAP file

**Error Response (404):**
```json
{
  "error": "File not found"
}
```

**Example:**
```bash
curl -O http://192.168.1.100:5000/api/pcap/aa-bb-cc-dd-ee-ff/capture_20231018_143025.pcap
```

---

### System Status

#### Get System Status

**Endpoint:** `GET /api/system/status`

**Description:** Retrieves overall system status including AP, recording, and host count.

**Response:**
```json
{
  "ap": {
    "running": true,
    "ssid": "HostDetection-AP",
    "interface": "wlan0",
    "ip": "192.168.10.1"
  },
  "recording": {
    "recording": true,
    "storage_path": "/path/to/pcap_storage"
  },
  "host_count": 5
}
```

**Example:**
```bash
curl http://192.168.1.100:5000/api/system/status
```

---

## Web Interface Endpoints

### Dashboard

**Endpoint:** `GET /`

**Description:** Main dashboard page with controls and host list.

---

### Host Details Page

**Endpoint:** `GET /host/<mac_address>`

**Description:** Detailed information page for a specific host.

**Parameters:**
- `mac_address` (path): MAC address of the host

---

## Data Models

### Host Object

```json
{
  "mac": "string (MAC address)",
  "ip": "string (IP address) or null",
  "first_seen": "float (Unix timestamp)",
  "last_seen": "float (Unix timestamp)",
  "packet_count": "integer",
  "outgoing_packets": "integer",
  "active": "boolean"
}
```

### PCAP File Object

```json
{
  "filename": "string",
  "path": "string (full path)",
  "size": "integer (bytes)",
  "created": "float (Unix timestamp)"
}
```

### Response Object

```json
{
  "success": "boolean",
  "message": "string"
}
```

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200 OK`: Successful request
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

Error responses include a JSON object with an error message:

```json
{
  "error": "Error description"
}
```

or

```json
{
  "success": false,
  "message": "Error description"
}
```

## Rate Limiting

Currently, no rate limiting is implemented. For production use, consider implementing rate limiting to prevent abuse.

## Authentication

The current implementation does not include authentication. For production deployments, implement authentication using:

- HTTP Basic Authentication
- Token-based authentication (JWT)
- OAuth 2.0

## CORS

By default, CORS is not enabled. If you need to access the API from different origins, add Flask-CORS:

```bash
pip install flask-cors
```

Then in your application:

```python
from flask_cors import CORS
CORS(app)
```

## Examples

### Python Example

```python
import requests

# Start AP
response = requests.post('http://192.168.1.100:5000/api/ap/start')
print(response.json())

# Get hosts
response = requests.get('http://192.168.1.100:5000/api/hosts')
hosts = response.json()
for host in hosts:
    print(f"{host['mac']}: {host['packet_count']} packets")
```

### JavaScript Example

```javascript
// Start recording
fetch('http://192.168.1.100:5000/api/recording/start', {
    method: 'POST'
})
.then(response => response.json())
.then(data => console.log(data));

// Get system status
fetch('http://192.168.1.100:5000/api/system/status')
.then(response => response.json())
.then(status => console.log(status));
```

### cURL Examples

```bash
# Get all hosts
curl http://192.168.1.100:5000/api/hosts | jq

# Start AP and recording
curl -X POST http://192.168.1.100:5000/api/ap/start
curl -X POST http://192.168.1.100:5000/api/recording/start

# Download PCAP file
curl -O http://192.168.1.100:5000/api/pcap/aa-bb-cc-dd-ee-ff/capture_20231018_143025.pcap
```

## Versioning

Current API version: 1.0

Future versions may include API versioning in the URL path (e.g., `/api/v1/hosts`).
