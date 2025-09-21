#!/usr/bin/env python3
"""
Platform utilities for Host Detection System.
Provides cross-platform compatibility functions.
"""

import platform
import sys
import os
import logging

logger = logging.getLogger(__name__)

def get_platform_info():
    """Get detailed platform information."""
    return {
        'system': platform.system(),
        'release': platform.release(),
        'version': platform.version(),
        'machine': platform.machine(),
        'processor': platform.processor(),
        'python_version': platform.python_version()
    }

def is_admin():
    """Check if the current process is running with administrator/root privileges."""
    try:
        system = platform.system()
        if system == 'Windows':
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        else:
            return os.geteuid() == 0
    except:
        return False

def get_privilege_command():
    """Get the command needed to run with elevated privileges."""
    system = platform.system()
    if system == 'Windows':
        return "Run Command Prompt as Administrator"
    else:
        return "sudo"

def get_python_command():
    """Get the appropriate Python command for the platform."""
    system = platform.system()
    if system == 'Windows':
        return "python"
    else:
        return "python3"

def format_interface_name(interface_name):
    """Format interface name for display based on platform."""
    system = platform.system()
    if system == 'Windows':
        # Windows interface names might be long, show them as-is
        return interface_name
    else:
        # Unix-like systems typically have shorter names
        return interface_name

def get_common_interface_names():
    """Get list of common interface names for the platform."""
    system = platform.system()
    if system == 'Windows':
        return [
            'Ethernet',
            'Wi-Fi',
            'Wireless Network Connection',
            'Local Area Connection',
            'Ethernet 2',
            'WiFi'
        ]
    else:
        return [
            'eth0',
            'eth1',
            'wlan0',
            'wlp2s0',
            'enp0s3',
            'ens33'
        ]

def show_platform_requirements():
    """Display platform-specific requirements and setup instructions."""
    system = platform.system()
    python_cmd = get_python_command()
    
    print(f"\n=== Platform Information ===")
    print(f"System: {system}")
    print(f"Python Command: {python_cmd}")
    print(f"Running as Admin/Root: {is_admin()}")
    
    print(f"\n=== Requirements for {system} ===")
    if system == 'Windows':
        print("- Python 3.6+")
        print("- Administrator privileges for promiscuous mode")
        print("- WinPcap or Npcap installed")
        print("\nTo run with elevated privileges:")
        print("1. Open Command Prompt as Administrator")
        print(f"2. Run: {python_cmd} main.py <mode>")
    else:
        print("- Python 3.6+")
        print("- Root privileges (sudo) for promiscuous mode") 
        print("- libpcap installed")
        print(f"\nTo run with elevated privileges:")
        print(f"sudo {python_cmd} main.py <mode>")
    
    print(f"\nCommon interface names for {system}:")
    for iface in get_common_interface_names():
        print(f"  - {iface}")

if __name__ == "__main__":
    show_platform_requirements()