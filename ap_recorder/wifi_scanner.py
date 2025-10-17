"""WiFi AP Scanner - Scans available WiFi access points and allows cloning their settings."""

import subprocess
import re
import sys
from typing import List, Dict, Optional


class WiFiScanner:
    """Scans for available WiFi access points and provides configuration info."""
    
    def __init__(self, interface: str = "wlan0"):
        """Initialize the WiFi scanner.
        
        Args:
            interface: Network interface to use for scanning (default: wlan0)
        """
        self.interface = interface
    
    def scan(self) -> List[Dict[str, str]]:
        """Scan for available WiFi access points.
        
        Returns:
            List of dictionaries containing AP information:
            - ssid: Network name
            - bssid: MAC address of the AP
            - channel: WiFi channel number
            - signal: Signal strength in dBm
            - security: Encryption type (WPA2, WPA, WEP, Open)
            - frequency: Frequency in MHz
        """
        try:
            # Use nmcli to scan for WiFi networks
            # First, rescan to get fresh data
            subprocess.run(['sudo', 'nmcli', 'device', 'wifi', 'rescan'],
                          capture_output=True, timeout=10)
            
            # Get the list of networks
            result = subprocess.run(['sudo', 'nmcli', '-f', 'SSID,BSSID,CHAN,SIGNAL,SECURITY,FREQ', 
                                   'device', 'wifi', 'list'],
                                  capture_output=True, text=True, timeout=10)
            
            if result.returncode != 0:
                print(f"Error scanning WiFi: {result.stderr}")
                return []
            
            # Parse the output
            lines = result.stdout.strip().split('\n')
            if len(lines) < 2:
                return []
            
            # Skip header line
            aps = []
            for line in lines[1:]:
                parts = line.split()
                if len(parts) >= 4:
                    # Parse the line - format: SSID BSSID CHAN SIGNAL SECURITY FREQ
                    # SSID might contain spaces, BSSID is MAC address format
                    bssid_pattern = r'([0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2})'
                    match = re.search(bssid_pattern, line)
                    
                    if match:
                        bssid = match.group(1)
                        bssid_pos = line.index(bssid)
                        ssid = line[:bssid_pos].strip()
                        
                        # Get rest of fields after BSSID
                        rest = line[bssid_pos + len(bssid):].split()
                        
                        if len(rest) >= 2:
                            channel = rest[0]
                            signal = rest[1]
                            security = rest[2] if len(rest) > 2 else "Open"
                            frequency = rest[3] if len(rest) > 3 else "Unknown"
                            
                            # Clean up security field - combine multiple words if needed
                            if len(rest) > 3:
                                security_parts = rest[2:-1]
                                security = ' '.join(security_parts)
                            
                            aps.append({
                                'ssid': ssid if ssid else "(Hidden Network)",
                                'bssid': bssid,
                                'channel': channel,
                                'signal': signal,
                                'security': security if security else "Open",
                                'frequency': frequency
                            })
            
            return aps
            
        except subprocess.TimeoutExpired:
            print("WiFi scan timed out")
            return []
        except Exception as e:
            print(f"Error during WiFi scan: {e}")
            return []
    
    def print_aps(self, aps: List[Dict[str, str]]) -> None:
        """Print available APs in a formatted table.
        
        Args:
            aps: List of AP dictionaries from scan()
        """
        if not aps:
            print("No WiFi access points found.")
            return
        
        print("\n" + "="*100)
        print("Available WiFi Access Points")
        print("="*100)
        print(f"{'#':<4} {'SSID':<30} {'Channel':<8} {'Signal':<8} {'Security':<20} {'BSSID':<20}")
        print("-"*100)
        
        for i, ap in enumerate(aps, 1):
            ssid = ap['ssid'][:28] + '..' if len(ap['ssid']) > 30 else ap['ssid']
            print(f"{i:<4} {ssid:<30} {ap['channel']:<8} {ap['signal']:<8} "
                  f"{ap['security']:<20} {ap['bssid']:<20}")
        
        print("="*100)
    
    def print_config_info(self, ap: Dict[str, str]) -> None:
        """Print configuration information for copying to config.py.
        
        Args:
            ap: AP dictionary from scan()
        """
        print("\n" + "="*70)
        print("Configuration Information for config.py")
        print("="*70)
        print(f"AP_SSID = \"{ap['ssid']}\"")
        print(f"AP_CHANNEL = {ap['channel']}")
        
        # Determine encryption settings based on security
        security = ap['security'].upper()
        if 'WPA3' in security or 'WPA2' in security:
            print("# WPA2/WPA3 settings (recommended)")
            print("# AP_PASSWORD = \"your_password_here\"  # Minimum 8 characters")
            print("# Note: Password cannot be detected from scan")
        elif 'WPA' in security:
            print("# WPA settings")
            print("# AP_PASSWORD = \"your_password_here\"  # Minimum 8 characters")
        elif 'WEP' in security:
            print("# WEP encryption (not recommended - insecure)")
            print("# AP_PASSWORD = \"your_wep_key_here\"")
        else:
            print("# Open network (no password)")
            print("# AP_PASSWORD not required for open network")
        
        print(f"\n# Additional information:")
        print(f"# Original BSSID: {ap['bssid']}")
        print(f"# Frequency: {ap['frequency']} MHz")
        print(f"# Security: {ap['security']}")
        print("="*70 + "\n")
    
    def select_and_configure(self, aps: List[Dict[str, str]]) -> Optional[Dict[str, str]]:
        """Interactive selection of an AP to clone.
        
        Args:
            aps: List of AP dictionaries from scan()
            
        Returns:
            Selected AP dictionary, or None if cancelled
        """
        if not aps:
            print("No access points available to select.")
            return None
        
        self.print_aps(aps)
        
        print("\nSelect an access point to clone (enter number), or 0 to cancel:")
        
        try:
            choice = input("Selection: ").strip()
            
            if choice == '0':
                print("Selection cancelled.")
                return None
            
            index = int(choice) - 1
            
            if 0 <= index < len(aps):
                selected_ap = aps[index]
                print(f"\nYou selected: {selected_ap['ssid']}")
                self.print_config_info(selected_ap)
                return selected_ap
            else:
                print("Invalid selection.")
                return None
                
        except ValueError:
            print("Invalid input. Please enter a number.")
            return None
        except KeyboardInterrupt:
            print("\nSelection cancelled.")
            return None
    
    def update_config_file(self, ap: Dict[str, str], config_path: str = None) -> bool:
        """Update the config.py file with selected AP settings.
        
        Args:
            ap: Selected AP dictionary
            config_path: Path to config.py (default: auto-detect)
            
        Returns:
            True if successful, False otherwise
        """
        import os
        
        if config_path is None:
            # Auto-detect config path
            config_path = os.path.join(os.path.dirname(__file__), 'config.py')
        
        try:
            # Read current config
            with open(config_path, 'r') as f:
                lines = f.readlines()
            
            # Update relevant lines
            updated_lines = []
            for line in lines:
                if line.startswith('AP_SSID = '):
                    updated_lines.append(f'AP_SSID = "{ap["ssid"]}"\n')
                elif line.startswith('AP_CHANNEL = '):
                    updated_lines.append(f'AP_CHANNEL = {ap["channel"]}\n')
                else:
                    updated_lines.append(line)
            
            # Write updated config
            with open(config_path, 'w') as f:
                f.writelines(updated_lines)
            
            print(f"\n✓ Configuration updated successfully!")
            print(f"  SSID: {ap['ssid']}")
            print(f"  Channel: {ap['channel']}")
            print(f"\nNote: You may still need to set AP_PASSWORD manually in config.py")
            print(f"      if the network uses encryption (minimum 8 characters for WPA2).")
            
            return True
            
        except Exception as e:
            print(f"\n✗ Error updating config file: {e}")
            return False


def main():
    """Main function for standalone WiFi scanner."""
    print("="*70)
    print("WiFi Access Point Scanner")
    print("="*70)
    print("\nThis tool scans for available WiFi access points and allows you to")
    print("clone their settings for your HostDetection AP configuration.")
    print("\nNote: This tool requires root/sudo privileges to scan WiFi networks.")
    print("="*70)
    
    # Check if running with proper privileges
    import os
    if os.geteuid() != 0:
        print("\n⚠ WARNING: Not running as root. WiFi scanning requires sudo privileges.")
        print("Run with: sudo python3 -m ap_recorder.wifi_scanner")
        sys.exit(1)
    
    # Get interface from command line or use default
    interface = sys.argv[1] if len(sys.argv) > 1 else "wlan0"
    
    print(f"\nUsing interface: {interface}")
    print("Scanning for WiFi access points...\n")
    
    scanner = WiFiScanner(interface)
    aps = scanner.scan()
    
    if not aps:
        print("No access points found. Make sure your WiFi adapter is working.")
        sys.exit(1)
    
    # Interactive selection
    selected_ap = scanner.select_and_configure(aps)
    
    if selected_ap:
        print("\nWould you like to update config.py with these settings? (yes/no):")
        response = input().strip().lower()
        
        if response in ['yes', 'y']:
            scanner.update_config_file(selected_ap)
        else:
            print("\nConfiguration not updated. You can manually copy the settings above.")
    
    print("\nScanning complete.")


if __name__ == '__main__':
    main()
