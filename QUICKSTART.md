# Quick Start Guide

This guide will help you get HostDetection up and running quickly on your Raspberry Pi.

## Prerequisites

- Raspberry Pi 4B with Raspberry Pi OS installed
- External HDD connected and mounted
- Internet connection for initial setup

## Installation (5 minutes)

### 1. Update System
```bash
sudo apt-get update
sudo apt-get upgrade -y
```

### 2. Install Dependencies
```bash
sudo apt-get install -y hostapd dnsmasq python3-pip python3-venv tcpdump git
```

### 3. Clone Repository
```bash
cd /mnt/hdd  # Or your preferred location
git clone https://github.com/VictoKu1/HostDetection.git
cd HostDetection
```

### 4. Set Up Python Environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
deactivate
```

### 5. Configure (Optional)

**Option A: Scan and Clone an Existing WiFi AP**
```bash
# Run the WiFi scanner to clone an existing network's settings
sudo python3 scan_wifi.py
# Select a network to clone its SSID and channel settings
```

**Option B: Manually Edit Configuration**
Edit `ap_recorder/config.py` to customize:
- AP_SSID: Change your network name
- AP_PASSWORD: Change your password (min 8 characters)
- Other settings as needed

### 6. Run Pre-Activation Tests
```bash
# Verify everything is configured correctly
python3 tests/pre_activation_tests.py

# Or with root privileges for complete validation
sudo python3 tests/pre_activation_tests.py
```

**What it checks:**
- Configuration values (snaplen=12 bytes, rotation=60s)
- Dependencies installed (hostapd, dnsmasq, Flask, Scapy)
- Network interface available
- Permissions and file structure
- Security settings

**Fix any failures before proceeding!**

### 7. Start the Application
```bash
sudo ./start.sh
```

**WiFi AP Scanner**: When prompted, you can choose to scan and clone an existing WiFi network's settings. This allows your HostDetection AP to mimic an existing network.

## First Use

1. **Access the Web Interface**
   - Open browser: `http://<raspberry-pi-ip>:5000`
   - From the Pi itself: `http://localhost:5000`

2. **Start Monitoring**
   - Click "Start AP" button
   - Click "Start Recording" button
   - Wait for devices to connect to your AP

3. **View Connected Hosts**
   - Hosts will appear in the dashboard automatically
   - Click on any host to see details and download PCAPs

## Automatic Startup (Optional)

To run HostDetection on boot:

```bash
# Copy and edit the service file
sudo cp hostdetection.service /etc/systemd/system/
sudo nano /etc/systemd/system/hostdetection.service
# Update paths to match your installation

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable hostdetection.service
sudo systemctl start hostdetection.service
```

## Troubleshooting

### AP Won't Start
- Check WiFi adapter supports AP mode: `iw list | grep "Supported interface modes"`
- Ensure no other service is using wlan0: `sudo systemctl stop NetworkManager`

### No Packets Captured
- Verify recording is started after AP is running
- Check storage has space: `df -h`
- Ensure you have sudo/root privileges

### Web Interface Not Accessible
- Check Flask is running: `sudo systemctl status hostdetection` (if using service)
- Verify firewall allows port 5000: `sudo ufw allow 5000/tcp`
- Try accessing via IP address instead of hostname

## Common Tasks

### Change AP Name/Password
1. Edit `ap_recorder/config.py`
2. Restart the application

### View Logs
```bash
# If using systemd service
sudo journalctl -u hostdetection -f

# If running manually
# Logs appear in the terminal where you started the app
```

### Stop the System
```bash
# If running manually
Press Ctrl+C

# If using systemd service
sudo systemctl stop hostdetection
```

### Find PCAP Files
```bash
ls -R pcap_storage/
# Files are organized by host MAC address
```

## Next Steps

- Read the full [README.md](README.md) for detailed information
- Check [Configuration Guide](docs/configuration.md) for all options
- Review [API Documentation](docs/api.md) for programmatic access

## Getting Help

If you encounter issues:
1. Check the troubleshooting section above
2. Review logs for error messages
3. Ensure all dependencies are installed
4. Verify your Raspberry Pi meets the requirements

## Security Note

- Change the default AP password immediately
- Use strong passwords (min 12 characters recommended)
- Monitor who connects to your AP
- Review captured data regularly
- Keep the system updated
