# Configuration Guide

## Overview

The HostDetection system can be configured through the `ap_recorder/config.py` file. This guide explains all available configuration options.

## Configuration File Location

```
HostDetection/ap_recorder/config.py
```

## Configuration Options

### Access Point Configuration

```python
# Network SSID (name)
AP_SSID = "HostDetection-AP"

# WiFi password (minimum 8 characters for WPA2)
AP_PASSWORD = "hostdetect123"

# Network interface to use for AP
# Common values: wlan0, wlan1
AP_INTERFACE = "wlan0"

# WiFi channel (1-11 for 2.4GHz)
AP_CHANNEL = 6

# IP address for the AP
AP_IP = "192.168.10.1"

# Network subnet
AP_SUBNET = "192.168.10.0/24"

# DHCP range for connected clients
AP_DHCP_RANGE_START = "192.168.10.10"
AP_DHCP_RANGE_END = "192.168.10.100"
```

### Traffic Recording Configuration

```python
# Packet snapshot length in bytes (96 bits = 12 bytes)
# Captures the first 12 bytes (96 bits) of each packet as per requirements
PCAP_SNAPLEN = 12

# PCAP file rotation interval in seconds
# Default: 60 seconds (1 minute)
PCAP_ROTATION_INTERVAL = 60

# Directory for storing PCAP files
# Default: pcap_storage/ in project root
PCAP_STORAGE_PATH = "/path/to/storage"
```

### Host Detection Configuration

```python
# Time in seconds before a host is considered inactive
# Default: 300 seconds (5 minutes)
HOST_TIMEOUT = 300
```

### Flask Web Interface Configuration

```python
# Host address for Flask server
# Use 0.0.0.0 to listen on all interfaces
FLASK_HOST = "0.0.0.0"

# Port for Flask server
FLASK_PORT = 5000

# Debug mode (set to False in production)
FLASK_DEBUG = False
```

## Common Configuration Scenarios

### Scenario 1: Change AP Name and Password

```python
AP_SSID = "MyNetworkMonitor"
AP_PASSWORD = "SecurePassword123!"
```

**Important**: Password must be at least 8 characters for WPA2.

### Scenario 2: Use Different Network Interface

First, identify your interfaces:
```bash
ip link show
```

Then update the configuration:
```python
AP_INTERFACE = "wlan1"  # or your interface name
```

### Scenario 3: Custom Storage Location

```python
PCAP_STORAGE_PATH = "/mnt/hdd/network_captures"
```

Make sure the directory exists and has proper permissions:
```bash
sudo mkdir -p /mnt/hdd/network_captures
sudo chown -R $USER:$USER /mnt/hdd/network_captures
```

### Scenario 4: Different Network Subnet

```python
AP_IP = "10.0.0.1"
AP_SUBNET = "10.0.0.0/24"
AP_DHCP_RANGE_START = "10.0.0.10"
AP_DHCP_RANGE_END = "10.0.0.100"
```

### Scenario 5: Longer PCAP Rotation

```python
# Rotate every 5 minutes instead of 1 minute
PCAP_ROTATION_INTERVAL = 300
```

### Scenario 6: Capture More Packet Data

```python
# Capture first 200 bytes instead of 12 bytes (96 bits)
PCAP_SNAPLEN = 200
```

**Note**: Larger snaplen means larger PCAP files. The default is 12 bytes (96 bits) as per the requirements. Adjust based on your storage capacity and analysis needs.

## Advanced Configuration

### Using Different WiFi Channels

For less interference, try different channels:
```python
# 2.4GHz channels: 1, 6, 11 (non-overlapping)
AP_CHANNEL = 11
```

Check for channel congestion:
```bash
sudo iwlist wlan0 scan | grep Frequency
```

### Production Deployment

For production use:

```python
# Disable debug mode
FLASK_DEBUG = False

# Use strong password
AP_PASSWORD = "YourStrongPasswordHere!"

# Consider using HTTPS (requires additional setup)
```

### Storage Optimization

For limited storage:

```python
# Keep default minimal snaplen (12 bytes = 96 bits)
PCAP_SNAPLEN = 12

# Rotate more frequently
PCAP_ROTATION_INTERVAL = 30  # 30 seconds

# Implement cleanup (see host_detector.py)
HOST_TIMEOUT = 180  # 3 minutes
```

## Environment Variables

You can also use environment variables to override configuration:

```bash
export HOSTDETECTION_AP_SSID="MyCustomSSID"
export HOSTDETECTION_STORAGE_PATH="/custom/path"
```

Then in config.py:
```python
import os

AP_SSID = os.getenv('HOSTDETECTION_AP_SSID', 'HostDetection-AP')
PCAP_STORAGE_PATH = os.getenv('HOSTDETECTION_STORAGE_PATH', 'pcap_storage')
```

## Security Considerations

1. **Change Default Password**: Always change the default AP password
2. **Network Isolation**: Consider isolating the monitoring network
3. **Access Control**: Implement authentication for the web interface
4. **HTTPS**: Use HTTPS in production environments
5. **Data Retention**: Regularly clean up old PCAP files
6. **Firewall**: Configure firewall rules appropriately

## Validation

After making configuration changes:

1. Validate Python syntax:
```bash
python3 -m py_compile ap_recorder/config.py
```

2. Test the configuration:
```bash
python3 -c "from ap_recorder import config; print(config.AP_SSID)"
```

3. Restart the application to apply changes

## Configuration Backup

Always backup your configuration before making changes:

```bash
cp ap_recorder/config.py ap_recorder/config.py.backup
```

## Getting Help

If you encounter issues with configuration:
1. Check syntax errors in config.py
2. Verify file permissions
3. Review system logs
4. Consult the troubleshooting section in README.md
