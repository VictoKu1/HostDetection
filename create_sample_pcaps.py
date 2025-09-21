#!/usr/bin/env python3
"""
Create sample PCAP files for testing the PCAP management functionality.
"""

import os
import time
from packet_capture import PacketCapture

def create_sample_pcaps():
    """Create a few sample PCAP files for testing."""
    print("Creating sample PCAP files for testing...")
    
    # Create short captures with different names
    sample_configs = [
        {"name": "sample_capture_1.pcap", "duration": 5},
        {"name": "sample_capture_2.pcap", "duration": 3},
        {"name": "test_capture.pcap", "duration": 2},
    ]
    
    for config in sample_configs:
        print(f"\nCreating {config['name']} ({config['duration']} seconds)...")
        
        try:
            capturer = PacketCapture(duration=config['duration'])
            success = capturer.start_capture()
            
            if not success:
                print(f"Failed to start capture for {config['name']}")
                continue
            
            # Wait for capture to complete
            while capturer.is_capture_running():
                time.sleep(1)
            
            # Save with custom name
            if capturer.save_capture(config['name']):
                print(f"✓ Created {config['name']} with {len(capturer.get_packets())} packets")
            else:
                print(f"✗ Failed to save {config['name']}")
                
        except Exception as e:
            print(f"✗ Error creating {config['name']}: {e}")
    
    print("\nSample PCAP files creation completed!")
    print("You can now test the PCAP management features in the web interface.")

if __name__ == "__main__":
    create_sample_pcaps()