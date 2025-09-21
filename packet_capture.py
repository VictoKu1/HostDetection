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
from datetime import datetime
from scapy.all import sniff, wrpcap, get_if_list
import netifaces
import logging
from typing import Optional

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
        # Filter out loopback and invalid interfaces
        valid_interfaces = []
        for iface in interfaces:
            # Skip loopback and invalid interfaces
            if ('loopback' in iface.lower() or 
                'isatap' in iface.lower() or 
                'teredo' in iface.lower() or
                iface.startswith('Npcap')):
                continue
            valid_interfaces.append(iface)
        
        logger.debug(f"Valid Windows interfaces: {valid_interfaces}")
        
        # Try to find an interface with an active IP address
        for iface in valid_interfaces:
            try:
                # Convert Scapy interface name to netifaces format if needed
                netiface_name = self._convert_scapy_to_netiface(iface)
                if netiface_name:
                    addrs = netifaces.ifaddresses(netiface_name)
                    if netifaces.AF_INET in addrs:
                        # Check if it has a non-localhost IP
                        inet_addrs = addrs[netifaces.AF_INET]
                        for addr_info in inet_addrs:
                            ip = addr_info.get('addr', '')
                            if ip and not ip.startswith('127.') and not ip.startswith('169.254.'):
                                logger.info(f"Using Windows interface: {iface} (IP: {ip})")
                                return iface
            except (ValueError, KeyError, Exception) as e:
                logger.debug(f"Error checking interface {iface}: {e}")
                continue
        
        # Fallback to first valid interface
        if valid_interfaces:
            logger.warning(f"Using Windows fallback interface: {valid_interfaces[0]}")
            return valid_interfaces[0]
        
        # Final fallback - use None to let Scapy auto-detect
        logger.warning("No suitable Windows interface found, using auto-detection")
        return None
    
    def _convert_scapy_to_netiface(self, scapy_iface):
        """Convert Scapy interface name to netifaces compatible name on Windows."""
        try:
            # Get all netifaces interfaces and try to match
            netifaces_list = netifaces.interfaces()
            
            # Direct match first
            if scapy_iface in netifaces_list:
                return scapy_iface
            
            # Try to find by partial matching for common patterns
            scapy_lower = scapy_iface.lower()
            for neti_iface in netifaces_list:
                neti_lower = neti_iface.lower()
                # Match common patterns
                if ('ethernet' in scapy_lower and 'ethernet' in neti_lower) or \
                   ('wi-fi' in scapy_lower and ('wi-fi' in neti_lower or 'wireless' in neti_lower)) or \
                   ('wireless' in scapy_lower and ('wireless' in neti_lower or 'wi-fi' in neti_lower)):
                    return neti_iface
            
            return None
        except Exception:
            return None
    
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
        packet_count = len(self.packets)
        
        # Log progress at different intervals
        if packet_count == 1:
            logger.info("First packet captured successfully!")
        elif packet_count % 50 == 0:
            logger.info(f"Captured {packet_count} packets...")
    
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
                logger.info(f"Starting capture on interface: {self.interface}")
                logger.info(f"Platform: {platform.system()}")
                logger.info(f"Available interfaces: {get_if_list()}")
                
                # First try promiscuous mode
                try:
                    logger.info("Attempting capture in promiscuous mode...")
                    sniff(
                        iface=self.interface,
                        prn=self._packet_handler,
                        timeout=self.duration,
                        store=False,
                        promisc=True
                    )
                except (PermissionError, OSError) as perm_error:
                    logger.warning(f"Promiscuous mode failed: {perm_error}")
                    logger.info("Falling back to non-promiscuous mode...")
                    
                    # Fallback to non-promiscuous mode
                    sniff(
                        iface=self.interface,
                        prn=self._packet_handler,
                        timeout=self.duration,
                        store=False,
                        promisc=False
                    )
                    
            except PermissionError as perm_error:
                system = platform.system()
                if system == 'Windows':
                    logger.error("Permission denied. Try running Command Prompt as Administrator.")
                else:
                    logger.error("Permission denied. Try running with sudo.")
                logger.error(f"Permission error details: {perm_error}")
                
            except Exception as e:
                logger.error(f"Capture error: {e}")
                logger.error(f"Error type: {type(e).__name__}")
                logger.debug(f"Platform: {platform.system()}")
                logger.debug(f"Interface: {self.interface}")
                logger.debug(f"Duration: {self.duration}")
                
                # Try without specifying interface if current one fails
                if self.interface is not None:
                    logger.info("Retrying capture without specifying interface...")
                    try:
                        sniff(
                            prn=self._packet_handler,
                            timeout=self.duration,
                            store=False,
                            promisc=False
                        )
                    except Exception as retry_error:
                        logger.error(f"Retry also failed: {retry_error}")
                        
            finally:
                self.is_capturing = False
                packet_count = len(self.packets)
                logger.info(f"Capture completed. Total packets: {packet_count}")
                if packet_count == 0:
                    logger.warning("WARNING: No packets were captured! This could indicate:")
                    logger.warning("1. No network traffic during capture period")
                    logger.warning("2. Wrong network interface selected")
                    logger.warning("3. Firewall or security software blocking capture")
                    logger.warning("4. Interface is not active or connected")
        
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
    
    def save_capture(self, filename: Optional[str] = None):
        """Save captured packets to a file in the 'records' directory.

        Args:
            filename: Optional filename. If None, a timestamped name will be generated
                      as capture_YYYYMMDD_HHMMSS.pcap. Any provided filename will be
                      sanitized to prevent path traversal and saved under 'records/'.
        Returns:
            Optional[str]: The full path to the saved pcap file on success, None otherwise.
        """
        if not self.packets:
            logger.warning("No packets to save")
            return None

        try:
            # Ensure records directory exists
            records_dir = os.path.join(os.getcwd(), "records")
            os.makedirs(records_dir, exist_ok=True)

            # Build filename
            if not filename or not filename.lower().endswith('.pcap'):
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                safe_name = f"capture_{ts}.pcap"
            else:
                # Sanitize filename (no paths)
                safe_name = os.path.basename(filename)

            filepath = os.path.join(records_dir, safe_name)
            wrpcap(filepath, self.packets)
            logger.info(f"Saved {len(self.packets)} packets to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Error saving packets: {e}")
            return None
    
    def get_packets(self):
        """Return the list of captured packets."""
        return self.packets
    
    def is_capture_running(self):
        """Check if capture is currently running."""
        return self.is_capturing
    
    def list_interfaces(self):
        """List all available network interfaces with their details."""
        interfaces_info = []
        try:
            scapy_interfaces = get_if_list()
            netifaces_interfaces = netifaces.interfaces()
            
            logger.info("=== Available Network Interfaces ===")
            logger.info(f"Scapy interfaces: {scapy_interfaces}")
            logger.info(f"Netifaces interfaces: {netifaces_interfaces}")
            
            for iface in scapy_interfaces:
                info = {"name": iface, "has_ip": False, "ip_addresses": []}
                
                # Try to get IP address info
                try:
                    netiface_name = self._convert_scapy_to_netiface(iface) if platform.system().lower() == 'windows' else iface
                    if netiface_name and netiface_name in netifaces_interfaces:
                        addrs = netifaces.ifaddresses(netiface_name)
                        if netifaces.AF_INET in addrs:
                            info["has_ip"] = True
                            for addr_info in addrs[netifaces.AF_INET]:
                                ip = addr_info.get('addr', '')
                                if ip:
                                    info["ip_addresses"].append(ip)
                except Exception as e:
                    logger.debug(f"Error getting IP for {iface}: {e}")
                
                interfaces_info.append(info)
                logger.info(f"Interface: {iface} | Has IP: {info['has_ip']} | IPs: {info['ip_addresses']}")
            
            return interfaces_info
            
        except Exception as e:
            logger.error(f"Error listing interfaces: {e}")
            return []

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