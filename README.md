# Host Detection System

A comprehensive network analysis tool for detecting and monitoring hosts in your Local Area Network (LAN). This system captures network traffic in promiscuous mode, analyzes packets to identify active hosts, and provides both command-line and web-based interfaces for visualization and management.

## Features

- **Packet Capture**: Record network traffic for 1 minute in promiscuous mode
- **Host Detection**: Analyze captured packets to identify all hosts with IP and MAC addresses
- **JSON Export**: Export detected host information in structured JSON format
- **Web Interface**: User-friendly Flask web application with three main functions:
  - Start/monitor packet capture
  - Detect and analyze hosts
  - Visual results with detailed host information and packet counts
- **Command Line Interface**: Full CLI support for automated operations
- **Host Classification**: Distinguish between local and remote hosts
- **Real-time Monitoring**: Track capture progress and host detection status

## Installation

1. Clone the repository:
```bash
git clone https://github.com/VictoKu1/HostDetection.git
cd HostDetection
```

2. Create and activate a virtual environment (recommended):

**On Linux/Mac:**
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

**On Windows:**
```cmd
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

**Note**: Using a virtual environment is highly recommended to avoid conflicts with system packages and ensure clean dependency management.

## Usage

**Note**: If you used a virtual environment during installation, make sure to activate it before running any commands:

**On Linux/Mac:**
```bash
source venv/bin/activate
```

**On Windows:**
```cmd
venv\Scripts\activate
```

### Web Interface (Recommended)

Start the web application:

**On Linux/Mac:**
```bash
# For full functionality with promiscuous mode (requires root)
sudo python3 main.py web

# Or without sudo (limited functionality)
python3 main.py web
```

**On Windows:**
```cmd
# For full functionality (requires Administrator privileges)
# Run Command Prompt as Administrator, then:
python main.py web

# Or run normally (limited functionality)
python main.py web
```

Then open your browser to `http://localhost:5000`

**Web Interface Features:**
- **Home Page**: Central control panel with three main buttons
- **Packet Capture**: Click "Start Capture" to record 1 minute of traffic with real-time progress
- **Host Detection**: Click "Detect Hosts" to analyze captured traffic
- **Visualization**: Click "View Results" or visit `/visualize` for detailed host analysis

### Command Line Interface

#### Platform Information
Check your system's compatibility and see platform-specific instructions:
```bash
python3 main.py info    # Linux/Mac
python main.py info     # Windows
```

#### Full Pipeline (Capture + Detection)

**On Linux/Mac:**
```bash
sudo python3 main.py full --duration 60
```

**On Windows (Run as Administrator):**
```cmd
python main.py full --duration 60
```

#### Individual Operations

**Capture only:**

*Linux/Mac:*
```bash
sudo python3 main.py capture --duration 60 --interface eth0
```

*Windows (Run as Administrator):*
```cmd
python main.py capture --duration 60 --interface "Local Area Connection"
```

**Detection only:**
```bash
python3 main.py detect --pcap captured_packets.pcap  # Linux/Mac
python main.py detect --pcap captured_packets.pcap   # Windows
```

### API Endpoints

The web application provides RESTful API endpoints:

- `POST /api/start_capture` - Start packet capture
- `GET /api/capture_status` - Check capture progress
- `POST /api/detect_hosts` - Analyze captured traffic
- `GET /api/get_hosts` - Retrieve detected hosts
- `GET /api/download_results` - Download results as JSON

## Output Format

The system generates JSON output with the following structure:

```json
{
  "scan_time": "2025-09-21T11:06:37.896273",
  "total_hosts": 4,
  "hosts": [
    {
      "ip": "192.168.1.101",
      "mac": "aa:bb:cc:dd:ee:01",
      "is_local": true,
      "packet_count": 4,
      "detection_methods": ["ARP Request", "IP Traffic"],
      "first_seen": "2025-09-21T11:06:37.895623"
    }
  ]
}
```

## Host Information Fields

- **ip**: IP address of the detected host
- **mac**: MAC address of the host
- **is_local**: Boolean indicating if the host is in a private IP range
- **packet_count**: Number of packets observed for this host
- **detection_methods**: Methods used to detect the host (ARP Request, ARP Reply, IP Traffic)
- **first_seen**: Timestamp when the host was first detected

## Requirements

- Python 3.6+
- **Linux/Mac**: Root privileges (sudo) for promiscuous mode packet capture
- **Windows**: Administrator privileges for promiscuous mode packet capture
- Network interface access

### Dependencies

- `flask==2.3.3` - Web framework
- `scapy==2.5.0` - Packet manipulation and capture
- `netifaces==0.11.0` - Network interface detection
- `python-json-logger==2.0.7` - Structured logging

### Additional Windows Requirements

For Windows systems, you may also need:
- **WinPcap** or **Npcap** (recommended) for packet capture functionality
- Download from: https://nmap.org/npcap/ (Npcap is more modern and actively maintained)

## Architecture

The system consists of three main components:

1. **PacketCapture** (`packet_capture.py`): Handles network traffic capture using Scapy
2. **HostDetector** (`host_detection.py`): Analyzes packets to identify and classify hosts
3. **Flask Web App** (`app.py`): Provides web interface and API endpoints

## Security Notes

- **Linux/Mac**: Promiscuous mode requires root privileges (sudo)
- **Windows**: Promiscuous mode requires Administrator privileges  
- **Network Access**: The tool captures all network traffic on the specified interface
- **Local Network**: Designed for use on trusted local networks
- **Data Privacy**: Captured packets may contain sensitive information

## Limitations

- **Linux/Mac**: Requires root privileges (sudo) for full functionality
- **Windows**: Requires Administrator privileges for full functionality
- Detection accuracy depends on network activity during capture period
- Some hosts may not be detected if they're not actively communicating
- Works best on Ethernet networks

## Troubleshooting

**Permission Denied Error:**

*Linux/Mac:*
```bash
sudo python3 main.py web  # Run with sudo
```

*Windows:*
```cmd
# Run Command Prompt as Administrator, then:
python main.py web
```

**No Hosts Detected:**
- Ensure network activity during capture
- Try a longer capture duration
- Check network interface selection
- **Windows**: Try different interface names (use `ipconfig` to list interfaces)

**Web Interface Issues:**
- Check if port 5000 is available
- Ensure Flask is properly installed (and virtual environment is activated if used)
- Check browser console for JavaScript errors

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source. Please use responsibly and in accordance with local laws and regulations regarding network monitoring.