#!/usr/bin/env python3
"""
Host detection module for analyzing network traffic and identifying hosts.
This module processes captured packets to extract host information (IP, MAC addresses).
"""

import json
import logging
from collections import defaultdict
from scapy.all import rdpcap, Ether, IP, ARP
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HostDetector:
    def __init__(self):
        """Initialize the host detector."""
        self.hosts = {}
        self.packet_counts = defaultdict(int)
        
    def analyze_packets(self, packets):
        """
        Analyze a list of packets to detect hosts.
        
        Args:
            packets (list): List of scapy packets to analyze
            
        Returns:
            dict: Dictionary containing host information
        """
        logger.info(f"Analyzing {len(packets)} packets for host detection")
        
        self.hosts = {}
        self.packet_counts = defaultdict(int)
        
        for packet in packets:
            self._process_packet(packet)
        
        logger.info(f"Detected {len(self.hosts)} unique hosts")
        return self.hosts
    
    def analyze_pcap_file(self, filename):
        """
        Analyze a pcap file to detect hosts.
        
        Args:
            filename (str): Path to the pcap file
            
        Returns:
            dict: Dictionary containing host information
        """
        try:
            packets = rdpcap(filename)
            return self.analyze_packets(packets)
        except Exception as e:
            logger.error(f"Error reading pcap file {filename}: {e}")
            return {}
    
    def _process_packet(self, packet):
        """Process a single packet to extract host information."""
        try:
            # Process Ethernet layer
            if packet.haslayer(Ether):
                eth_layer = packet[Ether]
                src_mac = eth_layer.src
                dst_mac = eth_layer.dst
                
                # Process ARP packets (great for MAC-IP mapping)
                if packet.haslayer(ARP):
                    arp_layer = packet[ARP]
                    if arp_layer.op == 1:  # ARP request
                        self._add_host(arp_layer.psrc, arp_layer.hwsrc, "ARP Request")
                        self.packet_counts[arp_layer.psrc] += 1
                    elif arp_layer.op == 2:  # ARP reply
                        self._add_host(arp_layer.psrc, arp_layer.hwsrc, "ARP Reply")
                        self.packet_counts[arp_layer.psrc] += 1
                
                # Process IP packets
                if packet.haslayer(IP):
                    ip_layer = packet[IP]
                    src_ip = ip_layer.src
                    dst_ip = ip_layer.dst
                    
                    # Add source host
                    self._add_host(src_ip, src_mac, "IP Traffic")
                    self.packet_counts[src_ip] += 1
                    
                    # Add destination host if it's not a broadcast/multicast
                    if not self._is_broadcast_or_multicast(dst_ip):
                        self._add_host(dst_ip, dst_mac, "IP Traffic")
                        self.packet_counts[dst_ip] += 1
                
        except Exception as e:
            logger.debug(f"Error processing packet: {e}")
    
    def _add_host(self, ip, mac, detection_method):
        """Add or update host information."""
        if not ip or not mac or ip == "0.0.0.0":
            return
            
        # Filter out obviously invalid MAC addresses
        if mac == "00:00:00:00:00:00" or mac == "ff:ff:ff:ff:ff:ff":
            return
            
        # Check if this is a local/private IP
        is_local = self._is_local_ip(ip)
        
        if ip not in self.hosts:
            self.hosts[ip] = {
                "ip": ip,
                "mac": mac,
                "detection_methods": [detection_method],
                "is_local": is_local,
                "first_seen": datetime.now().isoformat(),
                "packet_count": 0
            }
        else:
            # Update existing host
            if detection_method not in self.hosts[ip]["detection_methods"]:
                self.hosts[ip]["detection_methods"].append(detection_method)
            
            # Update MAC if it was unknown or if this is more reliable
            if self.hosts[ip]["mac"] == "unknown" or detection_method.startswith("ARP"):
                self.hosts[ip]["mac"] = mac
    
    def _is_local_ip(self, ip):
        """Check if an IP address is in a private/local range."""
        try:
            parts = ip.split('.')
            if len(parts) != 4:
                return False
                
            first_octet = int(parts[0])
            second_octet = int(parts[1])
            
            # Private IP ranges
            if first_octet == 10:  # 10.0.0.0/8
                return True
            elif first_octet == 172 and 16 <= second_octet <= 31:  # 172.16.0.0/12
                return True
            elif first_octet == 192 and second_octet == 168:  # 192.168.0.0/16
                return True
            elif first_octet == 169 and second_octet == 254:  # 169.254.0.0/16 (link-local)
                return True
                
            return False
        except (ValueError, IndexError):
            return False
    
    def _is_broadcast_or_multicast(self, ip):
        """Check if an IP is broadcast or multicast."""
        try:
            parts = ip.split('.')
            if len(parts) != 4:
                return True
                
            first_octet = int(parts[0])
            last_octet = int(parts[3])
            
            # Multicast range
            if 224 <= first_octet <= 239:
                return True
                
            # Broadcast (ending in .255)
            if last_octet == 255:
                return True
                
            return False
        except (ValueError, IndexError):
            return True
    
    def get_hosts_json(self):
        """Return hosts information as JSON string."""
        # Update packet counts
        for ip in self.hosts:
            self.hosts[ip]["packet_count"] = self.packet_counts[ip]
        
        result = {
            "scan_time": datetime.now().isoformat(),
            "total_hosts": len(self.hosts),
            "hosts": list(self.hosts.values())
        }
        
        return json.dumps(result, indent=2)
    
    def save_hosts_json(self, filename="detected_hosts.json"):
        """Save detected hosts to a JSON file."""
        try:
            with open(filename, 'w') as f:
                f.write(self.get_hosts_json())
            logger.info(f"Saved host information to {filename}")
            return True
        except Exception as e:
            logger.error(f"Error saving JSON file: {e}")
            return False
    
    def get_hosts_dict(self):
        """Return hosts as a dictionary with packet counts."""
        # Update packet counts
        for ip in self.hosts:
            self.hosts[ip]["packet_count"] = self.packet_counts[ip]
        
        return {
            "scan_time": datetime.now().isoformat(),
            "total_hosts": len(self.hosts),
            "hosts": list(self.hosts.values())
        }

if __name__ == "__main__":
    # Test the host detection functionality
    detector = HostDetector()
    
    # Try to analyze a pcap file if it exists
    import os
    if os.path.exists("captured_packets.pcap"):
        print("Analyzing captured packets...")
        hosts = detector.analyze_pcap_file("captured_packets.pcap")
        print(f"Detected {len(hosts)} hosts")
        print(detector.get_hosts_json())
        detector.save_hosts_json("test_hosts.json")
    else:
        print("No pcap file found. Run packet capture first.")