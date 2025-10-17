# Installation Guide

## Prerequisites

### Hardware Requirements
- Raspberry Pi 4B (or compatible model)
- External HDD for storage
- WiFi adapter capable of AP mode (most built-in adapters support this)
- MicroSD card with at least 16GB
- Power supply for Raspberry Pi

### Software Requirements
- Raspberry Pi OS (Debian-based) - Raspberry Pi OS Lite or Desktop
- Python 3.7 or higher
- Root/sudo access

## Step-by-Step Installation

### 1. Prepare Your Raspberry Pi

```bash
# Update system
sudo apt-get update
sudo apt-get upgrade -y
```

### 2. Mount External HDD

```bash
# Create mount point
sudo mkdir -p /mnt/hdd

# Find your HDD device (usually /dev/sda1)
lsblk

# Mount the HDD
sudo mount /dev/sda1 /mnt/hdd

# Add to /etc/fstab for automatic mounting on boot
echo "/dev/sda1 /mnt/hdd ext4 defaults 0 2" | sudo tee -a /etc/fstab
```

### 3. Install System Dependencies

```bash
# Install required system packages
sudo apt-get install -y \
    hostapd \
    dnsmasq \
    python3-pip \
    python3-venv \
    tcpdump \
    git
```

### 4. Clone the Repository

```bash
# Navigate to your HDD
cd /mnt/hdd

# Clone the repository
git clone https://github.com/VictoKu1/HostDetection.git

# Navigate to the project directory
cd HostDetection
```

### 5. Set Up Python Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install Python dependencies
pip install -r requirements.txt
```

### 6. Configure System Permissions

#### Option 1: Run with sudo (Recommended)
The application requires root privileges for:
- Creating and managing the Access Point
- Capturing network packets
- Configuring network interfaces

Simply run the application with sudo (see Usage section).

#### Option 2: Set Capabilities (Advanced)
```bash
# Allow Python to capture packets without sudo
sudo setcap cap_net_raw,cap_net_admin=eip $(readlink -f venv/bin/python3)
```

Note: This option still requires sudo for AP management.

### 7. Run Pre-Activation Tests

Before starting the system, validate your installation:

```bash
# From the project directory
python3 tests/pre_activation_tests.py

# Or with root privileges for complete testing
sudo python3 tests/pre_activation_tests.py
```

The test suite will check:
- ✓ Configuration settings match requirements
- ✓ All system dependencies installed
- ✓ Python packages available
- ✓ Network interface exists
- ✓ Permissions correctly set
- ✓ File structure complete

**Expected output when ready:**
```
✓ PASS: PCAP_SNAPLEN correct - Set to 12 bytes (96 bits) as required
✓ PASS: PCAP_ROTATION_INTERVAL correct - Set to 60 seconds as required
✓ PASS: hostapd installed - Access Point management
...
✓ ALL TESTS PASSED - System is ready for activation
```

**Fix any failures before proceeding.** See `tests/README.md` for troubleshooting.

### 8. Configure Firewall (if enabled)

```bash
# Allow Flask web interface
sudo ufw allow 5000/tcp

# Or disable firewall (not recommended for production)
sudo ufw disable
```

### 9. Stop Conflicting Services

```bash
# Stop and disable NetworkManager for the AP interface
sudo systemctl stop NetworkManager
# Or configure NetworkManager to ignore the AP interface
```

## Verification

After installation, verify everything is working:

```bash
# Check Python version
python3 --version

# Check installed packages
pip list

# Verify hostapd
hostapd -v

# Verify dnsmasq
dnsmasq --version

# Verify tcpdump
tcpdump --version
```

## Troubleshooting Installation

### WiFi Adapter Not Detected
```bash
# List network interfaces
ip link show

# Check if interface supports AP mode
iw list | grep "Supported interface modes" -A 8
```

### Permission Denied Errors
- Ensure you're running with sudo or have set capabilities correctly
- Check file permissions in the project directory

### Package Installation Failures
```bash
# Clean package cache
sudo apt-get clean
sudo apt-get update

# Try installing packages individually
sudo apt-get install -y hostapd
sudo apt-get install -y dnsmasq
```

### Python Dependencies Issues
```bash
# If scapy installation fails, install dependencies
sudo apt-get install -y python3-dev libpcap-dev

# Reinstall requirements
pip install --no-cache-dir -r requirements.txt
```

## Next Steps

After successful installation:
1. Review and customize the configuration in `ap_recorder/config.py`
2. Read the [Configuration Guide](configuration.md)
3. Follow the [Usage Guide](../README.md#usage) to start the system
