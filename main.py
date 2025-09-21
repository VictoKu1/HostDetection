#!/usr/bin/env python3
"""
Main script for Host Detection System.
This script can be used to run the system in different modes.
Cross-platform compatible for Linux, Mac, and Windows.
"""

import sys
import argparse
import time
import platform
from packet_capture import PacketCapture
from host_detection import HostDetector
from platform_utils import show_platform_requirements, is_admin, get_privilege_command, get_python_command

def capture_mode(duration=60, interface=None):
    """Run packet capture mode."""
    print(f"Starting packet capture for {duration} seconds...")
    
    # Check if running with appropriate privileges
    if not is_admin():
        privilege_cmd = get_privilege_command()
        python_cmd = get_python_command()
        print(f"Warning: Running without elevated privileges.")
        print(f"For full functionality, use: {privilege_cmd} {python_cmd} main.py capture")
    
    capturer = PacketCapture(interface=interface, duration=duration)
    
    if not capturer.start_capture():
        print("Failed to start capture")
        return False
    
    # Wait for capture to complete
    while capturer.is_capture_running():
        time.sleep(1)
        print(".", end="", flush=True)
    
    print(f"\nCapture completed. {len(capturer.get_packets())} packets captured.")
    
    # Save capture
    filename = "captured_packets.pcap"
    if capturer.save_capture(filename):
        print(f"Packets saved to {filename}")
        return True
    
    return False

def detect_mode(pcap_file="captured_packets.pcap"):
    """Run host detection mode."""
    print(f"Analyzing packets from {pcap_file}...")
    
    detector = HostDetector()
    hosts = detector.analyze_pcap_file(pcap_file)
    
    if not hosts:
        print("No hosts detected or error reading file.")
        return False
    
    print(f"Detected {len(hosts)} hosts:")
    
    # Print results
    for ip, info in hosts.items():
        print(f"  {ip} -> {info['mac']} ({info['packet_count']} packets)")
    
    # Save JSON
    json_file = "detected_hosts.json"
    if detector.save_hosts_json(json_file):
        print(f"Results saved to {json_file}")
        return True
    
    return False

def web_mode():
    """Run web interface mode."""
    from app import app
    
    system = platform.system()
    print("Starting Host Detection Web Interface...")
    
    if system == 'Windows':
        print("Note: For full functionality, run Command Prompt as Administrator to enable promiscuous mode")
    else:
        print("Note: For full functionality, run with sudo to enable promiscuous mode")
    
    print("Access the web interface at: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)

def main():
    parser = argparse.ArgumentParser(description='Host Detection System')
    parser.add_argument('mode', choices=['capture', 'detect', 'web', 'full', 'info'],
                       help='Operation mode')
    parser.add_argument('--duration', type=int, default=60,
                       help='Capture duration in seconds (default: 60)')
    parser.add_argument('--interface', type=str,
                       help='Network interface to use for capture')
    parser.add_argument('--pcap', type=str, default="captured_packets.pcap",
                       help='PCAP file to analyze (default: captured_packets.pcap)')
    
    args = parser.parse_args()
    
    if args.mode == 'info':
        show_platform_requirements()
        return True
    
    elif args.mode == 'capture':
        return capture_mode(args.duration, args.interface)
    
    elif args.mode == 'detect':
        return detect_mode(args.pcap)
    
    elif args.mode == 'web':
        web_mode()
        return True
    
    elif args.mode == 'full':
        print("Running full detection pipeline...")
        
        # Check privileges first
        if not is_admin():
            privilege_cmd = get_privilege_command()
            python_cmd = get_python_command()
            print(f"Warning: Running without elevated privileges.")
            print(f"For best results, use: {privilege_cmd} {python_cmd} main.py full")
        
        # Step 1: Capture
        if not capture_mode(args.duration, args.interface):
            print("Capture failed")
            return False
        
        # Step 2: Detect
        if not detect_mode("captured_packets.pcap"):
            print("Detection failed")
            return False
        
        print("Full pipeline completed successfully!")
        return True
    
    return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)