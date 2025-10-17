# HostDetection

A comprehensive network monitoring system for Raspberry Pi 4B that creates an access point, captures network traffic, and provides a web-based interface for analyzing connected hosts and their network activity.

## Features

- **WiFi AP Scanner**: Scan available WiFi networks and clone their settings (SSID, channel, security)
- **Access Point (AP) Creation**: Automatically creates and manages a WiFi access point
- **Traffic Recording**: Captures network traffic (96 bits / 12 bytes per packet) for all connected hosts
- **PCAP Storage**: Stores captured packets in PCAP format with 1-minute rotation
- **Host Detection**: Tracks all hosts with outgoing traffic
- **Web Interface**: Flask-based UI for controlling the system and viewing host information
- **Real-time Monitoring**: View connected hosts and their network activity in real-time

## System Requirements

- Raspberry Pi 4B (or compatible model)
- External HDD for storage
- WiFi adapter capable of AP mode
- Raspberry Pi OS (Debian-based)

## Installation

### 1. Clone the repository to your HDD

```bash
# Mount your HDD (adjust the path as needed)
sudo mkdir -p /mnt/hdd
sudo mount /dev/sda1 /mnt/hdd

# Clone the repository
cd /mnt/hdd
git clone https://github.com/VictoKu1/HostDetection.git
cd HostDetection
```

### 2. Install system dependencies

```bash
sudo apt-get update
sudo apt-get install -y hostapd dnsmasq python3-pip python3-venv tcpdump
```

### 3. Set up Python virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Important:** Create the virtual environment as a regular user (not with sudo) to avoid permission issues.

### 4. Configure system permissions

```bash
# Allow Python to capture packets without sudo (if needed)
sudo setcap cap_net_raw,cap_net_admin=eip $(readlink -f $(which python3))

# Or run the application with sudo (recommended for AP management)
```

## Configuration

### WiFi AP Scanner (Optional - Before First Run)

Before starting the system, you can scan available WiFi networks and clone their settings:

```bash
# Option 1: Run the standalone scanner
sudo python3 scan_wifi.py

# Option 2: Use the integrated scanner in the startup script
sudo ./start.sh
# Choose "yes" when prompted to scan WiFi APs
```

The scanner will:
1. Display all available WiFi access points with their details (SSID, Channel, Security, Signal strength)
2. Show configuration information in a format ready to copy to `config.py`
3. Optionally update `config.py` automatically with the selected AP settings

This is useful when you want your HostDetection AP to mimic an existing network, making it appear more familiar to devices.

### Manual Configuration

Edit the configuration in `ap_recorder/config.py` to customize:

- AP SSID and password
- Network interface names
- PCAP storage location
- Recording parameters

## Usage

### Starting the System

#### Option 1: Using the Startup Script (Recommended)

```bash
# First, create and set up the virtual environment as a regular user
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
deactivate

# Then make the script executable (first time only)
chmod +x start.sh

# Run the startup script with sudo
sudo ./start.sh
```

The startup script will:
1. Check all dependencies
2. Optionally prompt you to scan and clone WiFi AP settings
3. Start the HostDetection system

**WiFi AP Scanner**: When prompted, you can choose to scan available WiFi networks and clone their settings. This allows your AP to mimic an existing network's SSID and channel configuration.

#### Option 2: Manual Start

```bash
# Activate virtual environment
source venv/bin/activate

# Run the Flask application with sudo (required for AP and packet capture)
sudo venv/bin/python flask_ui/app.py
```

#### Option 3: Automatic Startup with systemd

To run HostDetection automatically on boot:

```bash
# Copy the service file to systemd directory
sudo cp hostdetection.service /etc/systemd/system/

# Edit the service file to match your installation path
sudo nano /etc/systemd/system/hostdetection.service
# Change WorkingDirectory and ExecStart paths if needed

# Reload systemd daemon
sudo systemctl daemon-reload

# Enable the service
sudo systemctl enable hostdetection.service

# Start the service
sudo systemctl start hostdetection.service

# Check status
sudo systemctl status hostdetection.service
```

### Accessing the Web Interface

Open a web browser and navigate to:
```
http://<raspberry-pi-ip>:5000
```

### Web Interface Features

1. **Control Panel**: Start/Stop AP and traffic recording
2. **Host List**: View all detected hosts with their MAC addresses and IP addresses
3. **Host Details**: Click on a host to view detailed information and captured packets
4. **PCAP Browser**: Select and download specific PCAP files for analysis

## Pre-Activation Testing

Before starting the system, run the comprehensive test suite to ensure everything is properly configured:

```bash
# Run all pre-activation tests
python3 tests/pre_activation_tests.py

# Or with root privileges for complete testing
sudo python3 tests/pre_activation_tests.py
```

The test suite validates:
- ✓ Configuration settings (SSID, password, snaplen=12 bytes, rotation=60s)
- ✓ System dependencies (hostapd, dnsmasq, tcpdump)
- ✓ Python dependencies (Flask, Scapy, netifaces)
- ✓ Network interface availability
- ✓ File permissions and structure
- ✓ Security configuration

**Example output:**
```
✓ PASS: PCAP_SNAPLEN correct - Set to 12 bytes (96 bits) as required
✓ PASS: PCAP_ROTATION_INTERVAL correct - Set to 60 seconds (1 minute) as required
✓ PASS: hostapd installed - Access Point management
⚠ WARNING: Default AP password in use - Change for better security
```

See `tests/README.md` for detailed testing documentation.

## Project Structure

```
HostDetection/
├── ap_recorder/          # AP and traffic recording module
│   ├── __init__.py
│   ├── ap_manager.py    # Access Point management
│   ├── wifi_scanner.py  # WiFi AP scanner and cloning tool
│   ├── traffic_recorder.py  # Packet capture and storage
│   ├── host_detector.py # Host detection and tracking
│   └── config.py        # Configuration settings
├── flask_ui/            # Flask web application
│   ├── __init__.py
│   ├── app.py          # Main Flask application
│   ├── routes.py       # API endpoints
│   ├── templates/      # HTML templates
│   │   ├── index.html
│   │   └── host_details.html
│   └── static/         # CSS, JS, images
│       ├── css/
│       └── js/
├── tests/               # Pre-activation test suite
│   ├── __init__.py
│   ├── pre_activation_tests.py  # Comprehensive validation tests
│   └── README.md       # Testing documentation
├── docs/               # Documentation
│   ├── installation.md
│   ├── configuration.md
│   └── api.md
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
├── scan_wifi.py         # Standalone WiFi scanner tool
├── start.sh            # Startup script
└── hostdetection.service  # Systemd service file
```

## API Endpoints

- `GET /` - Main dashboard
- `POST /api/ap/start` - Start access point
- `POST /api/ap/stop` - Stop access point
- `GET /api/ap/status` - Get AP status
- `POST /api/recording/start` - Start traffic recording
- `POST /api/recording/stop` - Stop traffic recording
- `GET /api/recording/status` - Get recording status
- `GET /api/hosts` - List all detected hosts
- `GET /api/host/<mac_address>` - Get host details
- `GET /api/host/<mac_address>/pcaps` - List host's PCAP files
- `GET /api/pcap/<filename>` - Download PCAP file

## Security Considerations

- Change default AP password in configuration
- Use HTTPS for production deployment
- Implement authentication for web interface
- Regularly update system and dependencies
- Review captured data retention policies

## Troubleshooting

### AP won't start
- Check that your WiFi adapter supports AP mode
- Ensure hostapd and dnsmasq are properly installed
- Verify no other services are using the WiFi interface

### No packets captured
- Verify tcpdump is installed and has proper permissions
- Check that recording is started after AP is running
- Ensure storage location has sufficient space

### Web interface not accessible
- Verify Flask is running without errors
- Check firewall settings
- Ensure you're using the correct IP address and port

## Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This software is for educational and authorized network monitoring purposes only. Ensure you have proper authorization before monitoring network traffic. The authors are not responsible for misuse of this software.
