#!/usr/bin/env python3
"""
Packet capture module for recording LAN traffic in promiscuous mode.
This module captures network packets for 1 minute and saves them for analysis.
Cross-platform compatible for Linux, Mac, and Windows.
"""

import os
import sys
import time
import threading
import platform
from scapy.all import sniff, wrpcap, get_if_list
import netifaces
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PacketCapture:
    def __init__(self, interface=None, duration=60):
        """
        Initialize packet capture.
        
        Args:
            interface (str): Network interface to capture on. If None, auto-detect.
            duration (int): Capture duration in seconds (default: 60)
        """
        self.interface = interface or self._get_default_interface()
        self.duration = duration
        self.packets = []
        self.is_capturing = False
        self.capture_thread = None
        
    def _get_default_interface(self):
        """Get the default network interface for packet capture."""
        try:
            system = platform.system().lower()
            interfaces = get_if_list()
            
            logger.info(f"Detected platform: {system}")
            logger.debug(f"Available interfaces: {interfaces}")
            
            # Windows-specific interface detection
            if system == 'windows':
                return self._get_windows_interface(interfaces)
            
            # Linux/Mac interface detection
            else:
                return self._get_unix_interface(interfaces)
                
        except Exception as e:
            logger.error(f"Error detecting interface: {e}")
            # Platform-specific fallbacks
            if platform.system().lower() == 'windows':
                return 'Local Area Connection'
            else:
                return 'eth0'
    
    def _get_windows_interface(self, interfaces):
        """Get the best interface for Windows systems."""
        # Common Windows interface patterns to prioritize
        preferred_patterns = [
            'Ethernet',
            'Wi-Fi',
            'Wireless',
            'Local Area Connection'
        ]
        
        # First, try to find interfaces with IP addresses
        for iface in interfaces:
            try:
                addrs = netifaces.ifaddresses(iface)
                if netifaces.AF_INET in addrs:
                    # Check if it matches preferred patterns
                    for pattern in preferred_patterns:
                        if pattern.lower() in iface.lower():
                            logger.info(f"Using Windows interface: {iface}")
                            return iface
            except (ValueError, KeyError):
                continue
        
        # Fallback: first interface with IP address
        for iface in interfaces:
            try:
                addrs = netifaces.ifaddresses(iface)
                if netifaces.AF_INET in addrs:
                    logger.info(f"Using Windows fallback interface: {iface}")
                    return iface
            except (ValueError, KeyError):
                continue
        
        # Final fallback
        logger.warning("Using Windows final fallback: Local Area Connection")
        return 'Local Area Connection'
    
    def _get_unix_interface(self, interfaces):
        """Get the best interface for Unix-like systems (Linux/Mac)."""
        # Filter out loopback and look for active interfaces
        for iface in interfaces:
            if iface != 'lo' and not iface.startswith('docker'):
                try:
                    # Check if interface has IP address
                    addrs = netifaces.ifaddresses(iface)
                    if netifaces.AF_INET in addrs:
                        logger.info(f"Using interface: {iface}")
                        return iface
                except (ValueError, KeyError):
                    continue
        
        # Fallback to first non-loopback interface
        for iface in interfaces:
            if iface != 'lo':
                logger.warning(f"Using fallback interface: {iface}")
                return iface
                
        return 'eth0'  # Final fallback
    
    def _packet_handler(self, packet):
        """Handle captured packets."""
        self.packets.append(packet)
        if len(self.packets) % 100 == 0:
            logger.info(f"Captured {len(self.packets)} packets")
    
    def start_capture(self):
        """Start packet capture in a separate thread."""
        if self.is_capturing:
            logger.warning("Capture is already running")
            return False
            
        logger.info(f"Starting packet capture on {self.interface} for {self.duration} seconds")
        self.packets = []
        self.is_capturing = True
        
        def capture_worker():
            try:
                # Note: promiscuous mode requires elevated privileges
                # Linux/Mac: sudo python3 script.py
                # Windows: Run as Administrator
                sniff(
                    iface=self.interface,
                    prn=self._packet_handler,
                    timeout=self.duration,
                    store=False
                )
            except PermissionError:
                system = platform.system()
                if system == 'Windows':
                    logger.error("Permission denied. Run Command Prompt as Administrator for promiscuous mode.")
                else:
                    logger.error("Permission denied. Run with sudo for promiscuous mode.")
            except Exception as e:
                logger.error(f"Capture error: {e}")
                # Log additional info for debugging
                logger.debug(f"Platform: {platform.system()}")
                logger.debug(f"Interface: {self.interface}")
            finally:
                self.is_capturing = False
                logger.info(f"Capture completed. Total packets: {len(self.packets)}")
        
        self.capture_thread = threading.Thread(target=capture_worker)
        self.capture_thread.start()
        return True
    
    def stop_capture(self):
        """Stop the ongoing packet capture."""
        if not self.is_capturing:
            return
            
        logger.info("Stopping packet capture...")
        self.is_capturing = False
        
        if self.capture_thread and self.capture_thread.is_alive():
            self.capture_thread.join(timeout=5)
    
    def save_capture(self, filename="captured_packets.pcap"):
        """Save captured packets to a file."""
        if not self.packets:
            logger.warning("No packets to save")
            return False
            
        try:
            filepath = os.path.join(os.getcwd(), filename)
            wrpcap(filepath, self.packets)
            logger.info(f"Saved {len(self.packets)} packets to {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error saving packets: {e}")
            return False
    
    def get_packets(self):
        """Return the list of captured packets."""
        return self.packets
    
    def is_capture_running(self):
        """Check if capture is currently running."""
        return self.is_capturing

if __name__ == "__main__":
    # Test the packet capture functionality
    capturer = PacketCapture(duration=10)  # 10 seconds for testing
    
    print("Starting packet capture test...")
    capturer.start_capture()
    
    # Wait for capture to complete
    while capturer.is_capture_running():
        time.sleep(1)
    
    print(f"Captured {len(capturer.get_packets())} packets")
    capturer.save_capture("test_capture.pcap")