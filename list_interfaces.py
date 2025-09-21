#!/usr/bin/env python3
"""
Simple script to list all available network interfaces for debugging.
"""

from packet_capture import PacketCapture

def main():
    print("=== Network Interface Information ===\n")
    
    try:
        capturer = PacketCapture()
        interfaces = capturer.list_interfaces()
        
        if not interfaces:
            print("No interfaces found!")
            return
        
        print(f"Found {len(interfaces)} network interfaces:\n")
        
        for i, iface in enumerate(interfaces, 1):
            status = "✓ Active" if iface['has_ip'] else "✗ Inactive"
            print(f"{i}. {iface['name']}")
            print(f"   Status: {status}")
            if iface['ip_addresses']:
                print(f"   IP Addresses: {', '.join(iface['ip_addresses'])}")
            print()
        
        # Show recommended interface
        active_interfaces = [iface for iface in interfaces if iface['has_ip']]
        if active_interfaces:
            recommended = active_interfaces[0]
            print(f"Recommended interface: {recommended['name']}")
            print(f"IP: {', '.join(recommended['ip_addresses'])}")
        else:
            print("Warning: No active interfaces found with IP addresses!")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()