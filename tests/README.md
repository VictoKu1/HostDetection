# HostDetection Test Suite

This directory contains tests to validate the HostDetection system before activation.

## Test Files

### pre_activation_tests.py
Comprehensive validation tests to ensure the system is properly configured before activation.

### test_wifi_scanner.py
Tests for the WiFi AP scanner functionality using mock data (no hardware required).

## Pre-Activation Tests

The `pre_activation_tests.py` script performs comprehensive validation to ensure the system is properly configured and will work correctly when activated.

### What It Tests

1. **Configuration Values**
   - AP SSID and password validity
   - PCAP snaplen (12 bytes / 96 bits requirement)
   - Rotation interval (60 seconds requirement)
   - Storage path existence
   - IP configuration validity

2. **System Dependencies**
   - hostapd (Access Point management)
   - dnsmasq (DHCP server)
   - tcpdump (Packet capture)
   - python3 (Python interpreter)

3. **Python Dependencies**
   - Flask (web framework)
   - Scapy (packet manipulation)
   - netifaces (network interfaces)

4. **Network Interface**
   - Configured WiFi interface exists
   - Interface is available for use

5. **Permissions**
   - Root/sudo access (required for AP and packet capture)
   - PCAP storage directory is writable

6. **Core Functionality**
   - HostDetector class initialization
   - Data structures properly configured
   - Initial state is correct

7. **Flask Configuration**
   - Configured port is available
   - Debug mode settings
   - Binding configuration

8. **File Structure**
   - All required files are present
   - Project structure is complete

9. **Git Configuration**
   - .gitignore properly excludes PCAP files
   - Safe to commit without uploading captures

10. **Security Configuration**
    - Default password usage warning
    - Configuration customization checks

## Running the Tests

### Pre-Activation Tests

#### Basic Usage

```bash
# From the project root directory
python3 tests/pre_activation_tests.py
```

#### With Root Privileges (Recommended)

```bash
# Tests requiring root access will be properly validated
sudo python3 tests/pre_activation_tests.py
```

### WiFi Scanner Tests

Test the WiFi scanner functionality without requiring actual WiFi hardware:

```bash
# From the project root directory
python3 tests/test_wifi_scanner.py
```

These tests use mock data to verify:
- Scanner instantiation
- AP list printing
- Configuration info display
- Config file updates
- Various security type handling

### Expected Output

The script will run all tests and display results:

```
======================================================================
HostDetection Pre-Activation Test Suite
======================================================================

This test suite validates:
1. Configuration settings are correct
2. Required dependencies are installed
3. System permissions are properly set
4. Core functionality works as expected

======================================================================

--- Testing Configuration Values ---
✓ PASS: AP_SSID valid
  SSID: HostDetection-AP
✓ PASS: AP_PASSWORD valid
  Password length: 13 chars
...

======================================================================
TEST SUMMARY
======================================================================
Passed:   25
Failed:   0
Warnings: 2
======================================================================

✓ ALL TESTS PASSED - System is ready for activation
======================================================================
```

### Exit Codes

- `0` - All tests passed, system is ready
- `1` - Some tests failed, fix issues before activation

## Test Results Interpretation

### ✓ PASS
Test passed successfully. No action needed.

### ✗ FAIL
Test failed. You must fix this issue before activating the system.

Common failures and solutions:
- **Missing dependencies**: Install using `sudo apt-get install <package>` or `pip install <package>`
- **Invalid configuration**: Edit `ap_recorder/config.py` to fix the issue
- **Missing files**: Ensure all project files are present
- **Permission issues**: Run with sudo or fix file permissions

### ⚠ WARNING
Test passed with warnings. The system may work, but there are recommendations.

Common warnings:
- **Not running as root**: Some features require root privileges
- **Port in use**: Another service may be using the Flask port
- **Default password**: Change for better security
- **Debug mode enabled**: Disable for production use

## Before Activation Checklist

Run the pre-activation tests and ensure:

1. ✓ All critical tests pass (no FAIL results)
2. ✓ Review and address warnings
3. ✓ Customize AP SSID and password if using defaults
4. ✓ Verify storage path has sufficient space
5. ✓ Confirm network interface is correct for your hardware
6. ✓ Have root/sudo access for activation

## Troubleshooting

### "Cannot import modules" Error

Make sure you're running from the project root directory:
```bash
cd /path/to/HostDetection
python3 tests/pre_activation_tests.py
```

### "Missing dependencies" Failures

Install system dependencies:
```bash
sudo apt-get update
sudo apt-get install hostapd dnsmasq tcpdump python3-pip
```

Install Python dependencies:
```bash
pip install -r requirements.txt
```

### "Not running as root" Warning

Many tests need root to check system capabilities:
```bash
sudo python3 tests/pre_activation_tests.py
```

### Network Interface Not Found

Edit `ap_recorder/config.py` and set `AP_INTERFACE` to your WiFi interface name:
```bash
# Find your interface
ip link show

# Edit config
nano ap_recorder/config.py
# Change: AP_INTERFACE = "your_interface_name"
```

## Adding More Tests

To add additional tests:

1. Create a new test function in `pre_activation_tests.py`:
```python
def test_new_feature(results):
    """Test description."""
    print("\n--- Testing New Feature ---")
    
    try:
        # Your test code here
        if condition_met:
            results.add_pass("Test name", "Success message")
        else:
            results.add_fail("Test name", "Failure message")
    except Exception as e:
        results.add_fail("Test name", f"Error: {e}")
```

2. Call it from `main()`:
```python
def main():
    # ... existing code ...
    test_new_feature(results)
    # ... rest of code ...
```

## Integration with CI/CD

The tests can be integrated into continuous integration pipelines:

```yaml
# Example GitHub Actions workflow
- name: Run Pre-Activation Tests
  run: |
    sudo python3 tests/pre_activation_tests.py
```

## Running Specific Test Categories

To run only specific test categories, you can modify the script or comment out test calls in the `main()` function.

## Support

If tests fail and you're unable to resolve the issue:
1. Check the error message for specific guidance
2. Review the relevant documentation in `docs/`
3. Ensure all installation steps were completed
4. Check system requirements in `README.md`

For more information, see:
- `docs/installation.md` - Installation guide
- `docs/configuration.md` - Configuration options
- `QUICKSTART.md` - Quick setup guide
- `README.md` - Main documentation
