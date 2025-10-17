# System Architecture

## Overview

HostDetection is designed as a modular system with clear separation of concerns. The architecture consists of three main layers:

1. **Network Layer** - Access Point and Packet Capture
2. **Application Layer** - Host Detection and Data Management
3. **Presentation Layer** - Web Interface and API

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Raspberry Pi 4B                         │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                  Presentation Layer                        │ │
│  │                                                            │ │
│  │  ┌──────────────────┐      ┌─────────────────────────┐  │ │
│  │  │   Web Interface  │      │     REST API            │  │ │
│  │  │   (HTML/CSS/JS)  │◄────►│   (Flask Routes)        │  │ │
│  │  │  - Dashboard     │      │  - /api/ap/*            │  │ │
│  │  │  - Host Details  │      │  - /api/recording/*     │  │ │
│  │  └──────────────────┘      │  - /api/hosts/*         │  │ │
│  │                            │  - /api/pcap/*          │  │ │
│  │                            └─────────────────────────┘  │ │
│  └────────────────────────────────┬────────────────────────┘ │
│                                   │                          │
│  ┌────────────────────────────────┼────────────────────────┐ │
│  │                  Application Layer                      │ │
│  │                                │                        │ │
│  │  ┌──────────────┐  ┌──────────▼────────┐  ┌──────────┐│ │
│  │  │  AP Manager  │  │  Host Detector    │  │  Config  ││ │
│  │  │              │  │                   │  │          ││ │
│  │  │ - Start/Stop │  │ - Track Hosts     │  │ Settings ││ │
│  │  │ - Configure  │  │ - MAC/IP Mapping  │  │          ││ │
│  │  │ - Monitor    │  │ - Statistics      │  │          ││ │
│  │  └──────┬───────┘  └───────────────────┘  └──────────┘│ │
│  │         │                      ▲                       │ │
│  │         │          ┌───────────┴──────────┐            │ │
│  │         │          │  Traffic Recorder    │            │ │
│  │         │          │                      │            │ │
│  │         │          │ - Packet Capture     │            │ │
│  │         │          │ - PCAP Storage       │            │ │
│  │         │          │ - 1-min Rotation     │            │ │
│  │         │          │ - 96-bit Snaplen     │            │ │
│  │         │          └──────────┬───────────┘            │ │
│  └─────────┼─────────────────────┼─────────────────────── ┘ │
│            │                     │                          │
│  ┌─────────┼─────────────────────┼────────────────────────┐ │
│  │         │    Network Layer    │                        │ │
│  │         │                     │                        │ │
│  │  ┌──────▼───────┐      ┌─────▼──────────┐             │ │
│  │  │   hostapd    │      │    tcpdump     │             │ │
│  │  │   dnsmasq    │      │    (scapy)     │             │ │
│  │  └──────┬───────┘      └────────────────┘             │ │
│  │         │                                              │ │
│  │  ┌──────▼───────────────────────────────────────────┐ │ │
│  │  │           WiFi Interface (wlan0)                 │ │ │
│  │  └──────────────────────────────────────────────────┘ │ │
│  └─────────────────────────────────────────────────────── ┘ │
│                                                             │
│  ┌─────────────────────────────────────────────────────── ┐ │
│  │                  Storage (HDD)                          │ │
│  │                                                         │ │
│  │  pcap_storage/                                          │ │
│  │  ├── aa-bb-cc-dd-ee-ff/                                │ │
│  │  │   ├── capture_20231018_143025.pcap                  │ │
│  │  │   └── capture_20231018_143125.pcap                  │ │
│  │  └── 11-22-33-44-55-66/                                │ │
│  │      └── capture_20231018_143030.pcap                  │ │
│  └─────────────────────────────────────────────────────── ┘ │
└─────────────────────────────────────────────────────────────┘

        External Devices (Phones, Laptops, etc.)
                        │
                        │ WiFi Connection
                        ▼
              Access Point (HostDetection-AP)
```

## Component Details

### Network Layer

#### WiFi Interface (wlan0)
- Physical WiFi adapter on Raspberry Pi
- Configured in AP (Access Point) mode
- Handles wireless communication

#### hostapd
- Creates and manages the WiFi Access Point
- Handles WPA2 encryption
- Manages client connections

#### dnsmasq
- Provides DHCP server functionality
- Assigns IP addresses to connected clients
- DNS resolution for local network

#### Packet Capture (Scapy/tcpdump)
- Captures all network traffic on the AP interface
- Applies 12-byte snaplen (96 bits as per requirements)
- Operates in promiscuous mode

### Application Layer

#### AP Manager (`ap_manager.py`)
- Controls hostapd and dnsmasq services
- Configures network interface
- Manages AP lifecycle (start/stop)
- Reports AP status

#### Traffic Recorder (`traffic_recorder.py`)
- Captures packets using Scapy
- Filters packets by source MAC
- Rotates PCAP files every 60 seconds
- Organizes files by host MAC address
- Manages storage in background threads
- Uses 12-byte snaplen (96 bits) as specified

#### Host Detector (`host_detector.py`)
- Tracks connected hosts
- Maps MAC addresses to IP addresses
- Counts packets per host
- Maintains active/inactive status
- Filters hosts with outgoing traffic

#### Config (`config.py`)
- Centralized configuration
- AP settings (SSID, password, channel)
- Recording parameters (snaplen, rotation)
- Storage paths
- Flask settings

### Presentation Layer

#### REST API (`routes.py`)
- RESTful endpoints for all operations
- JSON responses
- Authentication ready (future enhancement)
- CORS support (optional)

**Endpoints:**
- `/api/ap/*` - AP management
- `/api/recording/*` - Recording control
- `/api/hosts` - Host information
- `/api/host/<mac>/pcaps` - PCAP file access
- `/api/pcap/<file>` - File download

#### Web Interface (Templates + Static)
- **Dashboard** (`index.html`)
  - Control panel for AP and recording
  - Real-time host list
  - System status display
  
- **Host Details** (`host_details.html`)
  - Individual host information
  - PCAP file browser
  - Download functionality

- **Styling** (`style.css`)
  - Professional, responsive design
  - Modern gradient backgrounds
  - Animated interactions

- **JavaScript** (`main.js`, `host_details.js`)
  - API communication
  - Real-time updates
  - Interactive UI elements

## Data Flow

### Host Connection Flow
```
1. Device connects to AP
   └─> hostapd accepts connection
       └─> dnsmasq assigns IP
           └─> Packet Capture starts
               └─> Host Detector processes packets
                   └─> Traffic Recorder saves PCAPs
                       └─> Web UI displays host
```

### PCAP Storage Flow
```
1. Packet captured with 12-byte snaplen (96 bits)
   └─> Packet callback invoked
       └─> Source MAC extracted
           └─> Packet buffered in memory
               └─> Every 60 seconds:
                   └─> Buffer written to PCAP file
                       └─> File saved in pcap_storage/<mac>/
                           └─> Buffer cleared
```

### User Interaction Flow
```
1. User opens web interface
   └─> Browser loads HTML/CSS/JS
       └─> JavaScript polls API every 5 seconds
           └─> API queries components
               └─> Components return status/data
                   └─> UI updates in real-time
```

## Scalability Considerations

### Current Limits
- Designed for small networks (10-50 hosts)
- 96-bit snaplen keeps storage manageable
- 1-minute rotation prevents large file accumulation
- Single-threaded packet capture

### Performance Optimizations
- Background threads for PCAP rotation
- In-memory packet buffering
- Efficient host tracking with dictionaries
- Minimal packet processing overhead

### Future Enhancements
- Database for host history
- Packet analysis and statistics
- Multi-interface support
- Distributed deployment
- Real-time stream processing

## Security Architecture

### Current Security
- WPA2 encryption for AP
- PCAP files excluded from git
- Root privileges required for operations
- Local-only access by default

### Recommended Enhancements
- Web interface authentication
- HTTPS/TLS encryption
- API key authentication
- Rate limiting
- Input validation
- CSRF protection
- Session management

## Deployment Options

### Standalone Mode (Default)
- All components on single Raspberry Pi
- Self-contained system
- Easy to deploy and manage

### Service Mode (systemd)
- Automatic startup on boot
- System service integration
- Centralized logging
- Process monitoring

### Development Mode
- Manual startup with start.sh
- Console logging
- Easy debugging
- Quick iteration

## Technology Stack

- **Language:** Python 3.7+
- **Web Framework:** Flask 2.3.3
- **Packet Capture:** Scapy 2.5.0
- **Network Tools:** hostapd, dnsmasq, tcpdump
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **OS:** Raspberry Pi OS (Debian-based)
- **Storage:** PCAP format

## Error Handling

### Component Failures
- AP fails to start → Return error to UI, log details
- Recording fails → Return error to UI, log details
- Storage full → Log warning, stop recording
- Network interface unavailable → Return error, suggest solutions

### Recovery Mechanisms
- Automatic restart via systemd
- Graceful degradation (UI works without AP)
- Error messages guide user actions
- Logs for troubleshooting
