"""Traffic Recorder - Captures and stores network traffic in PCAP format."""

import os
import time
import threading
from datetime import datetime
from scapy.all import sniff, wrpcap, PcapWriter
from . import config


class TrafficRecorder:
    """Records network traffic and saves to PCAP files."""
    
    def __init__(self, host_detector):
        self.is_recording = False
        self.capture_thread = None
        self.rotation_thread = None
        self.current_packets = []
        self.packet_lock = threading.Lock()
        self.host_detector = host_detector
        self.host_pcap_writers = {}  # MAC -> PcapWriter
        self.host_packets = {}  # MAC -> [packets]
        self.stop_event = threading.Event()
        
    def _get_pcap_filename(self, mac_address):
        """Generate PCAP filename for a host.
        
        Args:
            mac_address: MAC address of the host
            
        Returns:
            Full path to PCAP file
        """
        # Create host directory
        mac_clean = mac_address.replace(':', '-')
        host_dir = os.path.join(config.PCAP_STORAGE_PATH, mac_clean)
        os.makedirs(host_dir, exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"capture_{timestamp}.pcap"
        
        return os.path.join(host_dir, filename)
    
    def _packet_callback(self, packet):
        """Callback for each captured packet.
        
        Args:
            packet: Scapy packet object
        """
        try:
            # Update host detector
            self.host_detector.process_packet(packet)
            
            # Get source MAC address
            if hasattr(packet, 'src'):
                src_mac = packet.src
                
                # Only record packets from hosts with outgoing traffic
                # Check if this is an outgoing packet (from a client, not to broadcast)
                if src_mac and src_mac != "ff:ff:ff:ff:ff:ff":
                    with self.packet_lock:
                        if src_mac not in self.host_packets:
                            self.host_packets[src_mac] = []
                        self.host_packets[src_mac].append(packet)
                        
        except Exception as e:
            # Silently ignore packet processing errors
            pass
    
    def _capture_packets(self):
        """Capture packets from the network interface."""
        try:
            # Start packet capture with snaplen
            sniff(
                iface=config.AP_INTERFACE,
                prn=self._packet_callback,
                store=False,
                stop_filter=lambda x: self.stop_event.is_set(),
                snaplen=config.PCAP_SNAPLEN
            )
        except Exception as e:
            print(f"Error during packet capture: {e}")
            self.is_recording = False
    
    def _rotate_pcaps(self):
        """Rotate PCAP files every minute."""
        while not self.stop_event.is_set():
            time.sleep(config.PCAP_ROTATION_INTERVAL)
            
            if not self.is_recording:
                break
            
            with self.packet_lock:
                # Save packets for each host
                for mac, packets in self.host_packets.items():
                    if packets:
                        try:
                            pcap_file = self._get_pcap_filename(mac)
                            wrpcap(pcap_file, packets)
                            print(f"Saved {len(packets)} packets for {mac} to {pcap_file}")
                        except Exception as e:
                            print(f"Error saving PCAP for {mac}: {e}")
                
                # Clear packet buffers
                self.host_packets.clear()
    
    def start(self):
        """Start recording traffic."""
        if self.is_recording:
            return {"success": False, "message": "Recording is already active"}
        
        try:
            self.stop_event.clear()
            self.is_recording = True
            
            # Start capture thread
            self.capture_thread = threading.Thread(target=self._capture_packets, daemon=True)
            self.capture_thread.start()
            
            # Start rotation thread
            self.rotation_thread = threading.Thread(target=self._rotate_pcaps, daemon=True)
            self.rotation_thread.start()
            
            return {"success": True, "message": "Recording started successfully"}
            
        except Exception as e:
            self.is_recording = False
            return {"success": False, "message": f"Failed to start recording: {str(e)}"}
    
    def stop(self):
        """Stop recording traffic."""
        if not self.is_recording:
            return {"success": False, "message": "Recording is not active"}
        
        try:
            self.is_recording = False
            self.stop_event.set()
            
            # Wait for threads to finish
            if self.capture_thread:
                self.capture_thread.join(timeout=5)
            if self.rotation_thread:
                self.rotation_thread.join(timeout=5)
            
            # Save any remaining packets
            with self.packet_lock:
                for mac, packets in self.host_packets.items():
                    if packets:
                        try:
                            pcap_file = self._get_pcap_filename(mac)
                            wrpcap(pcap_file, packets)
                        except Exception as e:
                            print(f"Error saving final PCAP for {mac}: {e}")
                
                self.host_packets.clear()
            
            return {"success": True, "message": "Recording stopped successfully"}
            
        except Exception as e:
            return {"success": False, "message": f"Error stopping recording: {str(e)}"}
    
    def get_status(self):
        """Get the current recording status."""
        return {
            "recording": self.is_recording,
            "storage_path": config.PCAP_STORAGE_PATH
        }
    
    def get_host_pcaps(self, mac_address):
        """Get list of PCAP files for a specific host.
        
        Args:
            mac_address: MAC address of the host
            
        Returns:
            List of PCAP filenames
        """
        mac_clean = mac_address.replace(':', '-')
        host_dir = os.path.join(config.PCAP_STORAGE_PATH, mac_clean)
        
        if not os.path.exists(host_dir):
            return []
        
        pcap_files = []
        for filename in os.listdir(host_dir):
            if filename.endswith('.pcap'):
                file_path = os.path.join(host_dir, filename)
                file_stat = os.stat(file_path)
                pcap_files.append({
                    'filename': filename,
                    'path': file_path,
                    'size': file_stat.st_size,
                    'created': file_stat.st_ctime
                })
        
        # Sort by creation time (newest first)
        pcap_files.sort(key=lambda x: x['created'], reverse=True)
        
        return pcap_files
