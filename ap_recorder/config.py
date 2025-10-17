"""Configuration settings for HostDetection system."""

import os

# Access Point Configuration
AP_SSID = "HostDetection-AP"
AP_PASSWORD = "hostdetect123"
AP_INTERFACE = "wlan0"
AP_CHANNEL = 6
AP_IP = "192.168.10.1"
AP_SUBNET = "192.168.10.0/24"
AP_DHCP_RANGE_START = "192.168.10.10"
AP_DHCP_RANGE_END = "192.168.10.100"

# Traffic Recording Configuration
# PCAP_SNAPLEN determines how many bytes of each packet are captured.
# 12 bytes (96 bits) was chosen to capture only the essential header fields (e.g., MAC addresses and EtherType)
# while minimizing storage usage and avoiding collection of payload data for privacy reasons.
# This value is based on system requirements to balance analysis capability with storage and privacy constraints.
PCAP_SNAPLEN = 12  # Capture 96 bits (12 bytes) per packet
PCAP_ROTATION_INTERVAL = 60  # Rotate PCAP files every 60 seconds (1 minute)
PCAP_STORAGE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pcap_storage")

# Ensure PCAP storage directory exists
os.makedirs(PCAP_STORAGE_PATH, exist_ok=True)

# Host Detection Configuration
HOST_TIMEOUT = 300  # Consider host inactive after 5 minutes of no traffic

# Flask Configuration
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000
FLASK_DEBUG = False
