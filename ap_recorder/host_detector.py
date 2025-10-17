"""Host Detector - Tracks hosts connected to the AP."""

import time
from collections import defaultdict
from . import config


class HostDetector:
    """Detects and tracks hosts on the network."""
    
    def __init__(self):
        self.hosts = {}  # MAC -> host info
        self.host_packets = defaultdict(int)  # MAC -> packet count
        self.last_seen = {}  # MAC -> timestamp
    
    def process_packet(self, packet):
        """Process a packet and update host information.
        
        Args:
            packet: Scapy packet object
        """
        try:
            # Check if packet has Ethernet layer
            if not hasattr(packet, 'src') or not hasattr(packet, 'dst'):
                return
            
            src_mac = packet.src
            dst_mac = packet.dst
            
            # Get IP addresses if available
            src_ip = None
            dst_ip = None
            
            if hasattr(packet, 'payload'):
                if hasattr(packet.payload, 'src'):
                    src_ip = packet.payload.src
                if hasattr(packet.payload, 'dst'):
                    dst_ip = packet.payload.dst
            
            # Update source host
            if src_mac and src_mac != "ff:ff:ff:ff:ff:ff":
                self._update_host(src_mac, src_ip, is_source=True)
            
            # Update destination host if it's not broadcast
            if dst_mac and dst_mac != "ff:ff:ff:ff:ff:ff":
                self._update_host(dst_mac, dst_ip, is_source=False)
                
        except Exception as e:
            # Silently ignore packet processing errors
            pass
    
    def _update_host(self, mac, ip=None, is_source=False):
        """Update host information."""
        current_time = time.time()
        
        if mac not in self.hosts:
            self.hosts[mac] = {
                'mac': mac,
                'ip': ip,
                'first_seen': current_time,
                'last_seen': current_time,
                'packet_count': 0,
                'outgoing_packets': 0
            }
        
        # Update host info
        if ip and ip != self.hosts[mac].get('ip'):
            self.hosts[mac]['ip'] = ip
        
        self.hosts[mac]['last_seen'] = current_time
        self.hosts[mac]['packet_count'] += 1
        
        if is_source:
            self.hosts[mac]['outgoing_packets'] += 1
        
        self.last_seen[mac] = current_time
    
    def get_hosts(self):
        """Get list of all detected hosts.
        
        Returns:
            List of host dictionaries
        """
        current_time = time.time()
        active_hosts = []
        
        for mac, host_info in self.hosts.items():
            # Only include hosts with outgoing traffic
            if host_info['outgoing_packets'] > 0:
                # Add active status
                is_active = (current_time - host_info['last_seen']) < config.HOST_TIMEOUT
                host_data = host_info.copy()
                host_data['active'] = is_active
                active_hosts.append(host_data)
        
        # Sort by last seen (most recent first)
        active_hosts.sort(key=lambda x: x['last_seen'], reverse=True)
        
        return active_hosts
    
    def get_host(self, mac):
        """Get information for a specific host.
        
        Args:
            mac: MAC address of the host
            
        Returns:
            Host information dictionary or None
        """
        if mac in self.hosts:
            current_time = time.time()
            host_data = self.hosts[mac].copy()
            is_active = (current_time - host_data['last_seen']) < config.HOST_TIMEOUT
            host_data['active'] = is_active
            return host_data
        return None
    
    def cleanup_inactive_hosts(self):
        """Remove hosts that haven't been seen for a long time."""
        current_time = time.time()
        timeout = config.HOST_TIMEOUT * 10  # Keep hosts for 10x the timeout period
        
        inactive_macs = [
            mac for mac, last_seen in self.last_seen.items()
            if (current_time - last_seen) > timeout
        ]
        
        for mac in inactive_macs:
            if mac in self.hosts:
                del self.hosts[mac]
            if mac in self.last_seen:
                del self.last_seen[mac]
            if mac in self.host_packets:
                del self.host_packets[mac]
