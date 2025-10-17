#!/usr/bin/env python3
"""
WiFi AP Scanner - Standalone tool

This tool scans for available WiFi access points and provides configuration
information that can be used to clone an existing AP's settings.

Usage:
    sudo python3 scan_wifi.py [interface]
    
    interface: Network interface to scan (default: wlan0)

Example:
    sudo python3 scan_wifi.py
    sudo python3 scan_wifi.py wlan0
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ap_recorder.wifi_scanner import main

if __name__ == '__main__':
    main()
