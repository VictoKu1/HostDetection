# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- WiFi AP Scanner functionality
  - Scan for available WiFi access points in range
  - Display detailed information (SSID, BSSID, channel, signal strength, security type)
  - Interactive selection to clone AP settings
  - Automatic configuration file updates
  - Support for various security types (WPA2, WPA3, WPA, WEP, Open)
  - Standalone tool (`scan_wifi.py`)
  - Integration with startup script
  - Python module support (`python3 -m ap_recorder.wifi_scanner`)
- WiFi Scanner documentation
  - Comprehensive usage guide (`docs/wifi_scanner.md`)
  - Examples and troubleshooting
  - API reference
- WiFi Scanner tests
  - Automated tests using mock data (`tests/test_wifi_scanner.py`)
  - No hardware required for testing

### Changed
- Updated startup script to offer WiFi scanning before starting the system
- Enhanced README with WiFi scanning documentation
- Updated QUICKSTART guide with WiFi scanner usage
- Updated tests documentation

## [1.0.0] - 2025-10-17

### Added
- Initial release of HostDetection
- Access Point creation and management
  - Configurable SSID and password
  - Support for multiple WiFi channels
  - DHCP server for connected clients
- Traffic recording functionality
  - Packet capture with configurable snaplen (default 96 bits)
  - Automatic PCAP file rotation (1-minute intervals)
  - Per-host PCAP storage
  - Support for monitoring hosts with outgoing traffic
- Host detection and tracking
  - Real-time host discovery
  - MAC and IP address tracking
  - Packet statistics (total and outgoing packets)
  - Active/inactive status monitoring
- Flask web interface
  - Dashboard with control panel
  - Start/Stop controls for AP and recording
  - Real-time host list with statistics
  - Host details page with PCAP file browser
  - Responsive, professional UI design
- RESTful API
  - AP management endpoints
  - Recording control endpoints
  - Host information endpoints
  - PCAP file download endpoint
  - System status endpoint
- Documentation
  - Comprehensive README
  - Installation guide
  - Configuration guide
  - API documentation
  - Quick start guide
  - Contributing guidelines
- Deployment tools
  - Startup script with dependency checking
  - systemd service file for automatic startup
  - Git ignore configuration for PCAP files
- Configuration system
  - Centralized configuration file
  - Customizable AP settings
  - Adjustable recording parameters
  - Flexible storage options

### Technical Details
- Python 3.7+ support
- Flask 2.3.3 for web framework
- Scapy 2.5.0 for packet capture
- Support for Raspberry Pi 4B
- PCAP format for packet storage
- Clean separation of concerns (ap_recorder, flask_ui modules)

### Security
- WPA2 encryption for Access Point
- PCAP files excluded from git repository
- Requires root privileges for security-sensitive operations

[1.0.0]: https://github.com/VictoKu1/HostDetection/releases/tag/v1.0.0
