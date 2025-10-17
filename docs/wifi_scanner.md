# WiFi AP Scanner Documentation

## Overview

The WiFi AP Scanner is a tool that allows you to scan for available WiFi access points in your area and clone their settings for your HostDetection AP. This is useful when you want your monitoring AP to blend in with existing networks or mimic a specific network's appearance.

## Features

- **Scan WiFi Networks**: Detects all available WiFi access points in range
- **Display Detailed Information**: Shows SSID, BSSID (MAC address), channel, signal strength, and security type
- **Configuration Preview**: Displays settings in a format ready to copy to `config.py`
- **Automatic Configuration**: Can automatically update your `config.py` file with selected AP settings
- **Interactive Selection**: Easy-to-use interface for choosing which AP to clone

## Usage

### Method 1: Standalone Scanner

Run the scanner directly:

```bash
sudo python3 scan_wifi.py [interface]
```

**Arguments:**
- `interface` (optional): Network interface to use for scanning (default: `wlan0`)

**Example:**
```bash
# Use default interface (wlan0)
sudo python3 scan_wifi.py

# Specify a different interface
sudo python3 scan_wifi.py wlan1
```

### Method 2: Integrated with Startup Script

The scanner is integrated into the main startup script:

```bash
sudo ./start.sh
```

When you run the startup script, you'll be prompted:
```
Would you like to scan for available WiFi APs and clone their settings?
This allows you to make your AP look like an existing network.
(yes/no, default: no):
```

Choose "yes" to launch the scanner before starting the HostDetection system.

### Method 3: Python Module

Use it programmatically in your own scripts:

```python
from ap_recorder.wifi_scanner import WiFiScanner

# Create scanner instance
scanner = WiFiScanner('wlan0')

# Scan for APs
aps = scanner.scan()

# Display results
scanner.print_aps(aps)

# Interactive selection
selected_ap = scanner.select_and_configure(aps)

# Update config file
if selected_ap:
    scanner.update_config_file(selected_ap)
```

## Interactive Workflow

When you run the scanner, you'll see:

1. **AP List Display:**
   ```
   ====================================================================================================
   Available WiFi Access Points
   ====================================================================================================
   #    SSID                           Channel  Signal   Security             BSSID               
   ----------------------------------------------------------------------------------------------------
   1    HomeNetwork                    6        -45      WPA2                 AA:BB:CC:DD:EE:FF   
   2    CoffeeShop_WiFi                11       -60      WPA2                 11:22:33:44:55:66   
   3    OpenNetwork                    1        -70      Open                 99:88:77:66:55:44   
   ====================================================================================================
   ```

2. **Selection Prompt:**
   ```
   Select an access point to clone (enter number), or 0 to cancel:
   Selection: 
   ```

3. **Configuration Preview:**
   ```
   ======================================================================
   Configuration Information for config.py
   ======================================================================
   AP_SSID = "HomeNetwork"
   AP_CHANNEL = 6
   # WPA2/WPA3 settings (recommended)
   # AP_PASSWORD = "your_password_here"  # Minimum 8 characters
   # Note: Password cannot be detected from scan

   # Additional information:
   # Original BSSID: AA:BB:CC:DD:EE:FF
   # Frequency: 2437 MHz
   # Security: WPA2
   ======================================================================
   ```

4. **Configuration Update Prompt:**
   ```
   Would you like to update config.py with these settings? (yes/no):
   ```

## Scanned Information

For each access point, the scanner provides:

| Field | Description | Example |
|-------|-------------|---------|
| **SSID** | Network name | "HomeNetwork" |
| **BSSID** | MAC address of the AP | AA:BB:CC:DD:EE:FF |
| **Channel** | WiFi channel number (1-14) | 6 |
| **Signal** | Signal strength in dBm | -45 |
| **Security** | Encryption type | WPA2, WPA, Open, etc. |
| **Frequency** | Operating frequency in MHz | 2437 |

## Configuration Settings Cloned

When you select an AP to clone, the following settings are updated in `config.py`:

### Automatically Updated
- **AP_SSID**: Set to match the selected network's SSID
- **AP_CHANNEL**: Set to match the selected network's channel

### Requires Manual Configuration
- **AP_PASSWORD**: Cannot be detected from scanning (for security reasons)
  - Must be set manually in `config.py`
  - Minimum 8 characters for WPA2
  - Not required for open networks

### Not Modified
- **AP_INTERFACE**: Network interface remains unchanged
- **AP_IP**: IP address settings remain unchanged
- **Other settings**: All other configuration parameters remain unchanged

## Security Considerations

### Privacy
- The scanner only reads publicly broadcast information
- Passwords cannot be detected or recovered through scanning
- No connection is made to scanned networks

### Password Security
- Even if you clone an AP's SSID and channel, you must set your own password
- Use a strong, unique password (minimum 8 characters, but 12+ recommended)
- Don't use the same password as the network you're cloning

### Legal and Ethical Use
- Cloning AP settings for legitimate monitoring purposes is legal
- Ensure you have authorization to monitor network traffic
- Be aware of privacy laws in your jurisdiction
- Never use cloned settings for malicious purposes (phishing, man-in-the-middle attacks, etc.)

## Requirements

### System Requirements
- Root/sudo privileges (required for WiFi scanning)
- WiFi adapter with scanning capabilities
- `nmcli` (NetworkManager command-line tool)

### Dependencies
The scanner uses system utilities that are typically pre-installed on most Linux distributions:
- `nmcli`: For WiFi scanning
- `subprocess`: For running system commands
- Standard Python libraries

## Troubleshooting

### "No WiFi access points found"

**Causes:**
- WiFi adapter is not detected or disabled
- Interface name is incorrect
- No networks in range
- Insufficient privileges

**Solutions:**
```bash
# Check if WiFi is enabled
nmcli radio wifi

# Enable WiFi if disabled
sudo nmcli radio wifi on

# Verify interface name
ip link show

# Check for available interfaces
nmcli device status

# Ensure running with sudo
sudo python3 scan_wifi.py
```

### "WiFi scan timed out"

**Causes:**
- WiFi adapter is busy or unresponsive
- System is under heavy load

**Solutions:**
```bash
# Restart NetworkManager
sudo systemctl restart NetworkManager

# Wait a moment and try again
sleep 5
sudo python3 scan_wifi.py
```

### "Error scanning WiFi"

**Causes:**
- Permission issues
- NetworkManager not running
- Hardware problems

**Solutions:**
```bash
# Check NetworkManager status
sudo systemctl status NetworkManager

# Start NetworkManager if not running
sudo systemctl start NetworkManager

# Check system logs for hardware errors
dmesg | grep -i wifi
```

### Scanner finds no networks but networks exist

**Causes:**
- Interface is in AP mode already
- Driver issues

**Solutions:**
```bash
# Stop any running AP
sudo killall hostapd
sudo killall dnsmasq

# Reset the interface
sudo ip link set wlan0 down
sudo ip link set wlan0 up

# Re-enable NetworkManager management
sudo nmcli dev set wlan0 managed yes

# Try scanning again
sudo python3 scan_wifi.py
```

## Examples

### Example 1: Basic Scan
```bash
$ sudo python3 scan_wifi.py
======================================================================
WiFi Access Point Scanner
======================================================================

Using interface: wlan0
Scanning for WiFi access points...

Available WiFi Access Points
[List of networks displayed]

Select an access point to clone (enter number), or 0 to cancel:
Selection: 1

Configuration Information for config.py
[Configuration details displayed]

Would you like to update config.py with these settings? (yes/no):
yes

✓ Configuration updated successfully!
```

### Example 2: Scan with Different Interface
```bash
$ sudo python3 scan_wifi.py wlan1
Using interface: wlan1
Scanning for WiFi access points...
[Results for wlan1]
```

### Example 3: Programmatic Use
```python
from ap_recorder.wifi_scanner import WiFiScanner

# Create scanner
scanner = WiFiScanner('wlan0')

# Scan and get results
aps = scanner.scan()

# Filter for strong signals only
strong_aps = [ap for ap in aps if int(ap['signal']) > -50]

# Display filtered results
scanner.print_aps(strong_aps)

# Get specific AP info
if strong_aps:
    scanner.print_config_info(strong_aps[0])
```

## Integration with HostDetection

The WiFi scanner integrates seamlessly with HostDetection:

1. **Pre-startup**: Use the scanner before first run to set up your AP
2. **Reconfiguration**: Run anytime to change your AP settings
3. **Multi-profile**: Create multiple config files for different scenarios

### Workflow Example

```bash
# Initial setup
cd HostDetection
sudo python3 scan_wifi.py
# Select a network to clone
# Update config.py

# Start HostDetection with cloned settings
sudo ./start.sh
```

### Benefits of Cloning

1. **Familiarity**: Devices may recognize the SSID and connect automatically
2. **Stealth**: Your monitoring AP looks like a legitimate network
3. **Testing**: Test how devices behave with specific network configurations
4. **Research**: Study network behavior under different channel/security conditions

## API Reference

### WiFiScanner Class

#### `__init__(interface='wlan0')`
Initialize the WiFi scanner.

**Parameters:**
- `interface` (str): Network interface to use for scanning

#### `scan() -> List[Dict[str, str]]`
Scan for available WiFi access points.

**Returns:**
- List of dictionaries, each containing:
  - `ssid`: Network name
  - `bssid`: MAC address
  - `channel`: Channel number
  - `signal`: Signal strength (dBm)
  - `security`: Encryption type
  - `frequency`: Frequency (MHz)

#### `print_aps(aps: List[Dict[str, str]]) -> None`
Print available APs in a formatted table.

#### `print_config_info(ap: Dict[str, str]) -> None`
Print configuration information for an AP.

#### `select_and_configure(aps: List[Dict[str, str]]) -> Optional[Dict[str, str]]`
Interactive selection of an AP to clone.

**Returns:**
- Selected AP dictionary or None if cancelled

#### `update_config_file(ap: Dict[str, str], config_path: str = None) -> bool`
Update the config.py file with selected AP settings.

**Parameters:**
- `ap`: Selected AP dictionary
- `config_path`: Path to config.py (auto-detected if None)

**Returns:**
- True if successful, False otherwise

## Future Enhancements

Potential features for future versions:

- [ ] Support for scanning 5GHz networks
- [ ] Export scan results to JSON/CSV
- [ ] Historical tracking of available networks
- [ ] Signal strength heatmap visualization
- [ ] Automatic optimal channel selection
- [ ] Multi-interface scanning
- [ ] Web UI integration for scanning
- [ ] Scheduled automatic rescanning

## Contributing

If you have suggestions for improving the WiFi scanner, please:

1. Open an issue describing your idea
2. Submit a pull request with your enhancement
3. Update documentation as needed

## License

The WiFi scanner is part of the HostDetection project and is licensed under the same MIT License. See the main LICENSE file for details.
