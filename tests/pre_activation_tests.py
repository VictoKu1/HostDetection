#!/usr/bin/env python3
"""
Pre-activation Test Suite for HostDetection System

This script performs comprehensive tests to verify:
1. Configuration settings are correct
2. Required dependencies are installed
3. System permissions are properly set
4. Network interfaces are available
5. Core functionality works as expected

Run this script before activating the HostDetection system to ensure
it will work correctly.

Usage:
    python3 tests/pre_activation_tests.py
    or
    python3 -m pytest tests/pre_activation_tests.py -v
"""

import os
import sys
import subprocess
import socket
import json
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Try to import modules - some failures are expected if dependencies aren't installed yet
config = None
HostDetector = None
import_errors = []

try:
    from ap_recorder import config
except ImportError as e:
    import_errors.append(f"config: {e}")

try:
    from ap_recorder.host_detector import HostDetector
except ImportError as e:
    import_errors.append(f"HostDetector: {e}")


class TestResults:
    """Track and display test results."""
    
    def __init__(self):
        self.passed = []
        self.failed = []
        self.warnings = []
    
    def add_pass(self, test_name, message=""):
        self.passed.append((test_name, message))
        print(f"✓ PASS: {test_name}")
        if message:
            print(f"  {message}")
    
    def add_fail(self, test_name, message=""):
        self.failed.append((test_name, message))
        print(f"✗ FAIL: {test_name}")
        if message:
            print(f"  {message}")
    
    def add_warning(self, test_name, message=""):
        self.warnings.append((test_name, message))
        print(f"⚠ WARNING: {test_name}")
        if message:
            print(f"  {message}")
    
    def print_summary(self):
        """Print test summary."""
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        print(f"Passed:   {len(self.passed)}")
        print(f"Failed:   {len(self.failed)}")
        print(f"Warnings: {len(self.warnings)}")
        print("="*70)
        
        if self.failed:
            print("\nFAILED TESTS:")
            for test_name, message in self.failed:
                print(f"  - {test_name}")
                if message:
                    print(f"    {message}")
        
        if self.warnings:
            print("\nWARNINGS:")
            for test_name, message in self.warnings:
                print(f"  - {test_name}")
                if message:
                    print(f"    {message}")
        
        print("\n" + "="*70)
        if not self.failed:
            print("✓ ALL TESTS PASSED - System is ready for activation")
        else:
            print("✗ SOME TESTS FAILED - Fix issues before activating")
        print("="*70 + "\n")
        
        return len(self.failed) == 0


def test_configuration_values(results):
    """Test that configuration values are valid."""
    print("\n--- Testing Configuration Values ---")
    
    if config is None:
        results.add_fail("Configuration module", "Could not import config - check Python path and dependencies")
        return
    
    # Test AP SSID
    if config.AP_SSID and len(config.AP_SSID) <= 32:
        results.add_pass("AP_SSID valid", f"SSID: {config.AP_SSID}")
    else:
        results.add_fail("AP_SSID invalid", "SSID must be 1-32 characters")
    
    # Test AP Password
    if config.AP_PASSWORD and len(config.AP_PASSWORD) >= 8:
        results.add_pass("AP_PASSWORD valid", f"Password length: {len(config.AP_PASSWORD)} chars")
    else:
        results.add_fail("AP_PASSWORD invalid", "Password must be at least 8 characters for WPA2")
    
    # Test PCAP snaplen
    if config.PCAP_SNAPLEN == 12:
        results.add_pass("PCAP_SNAPLEN correct", "Set to 12 bytes (96 bits) as required")
    else:
        results.add_fail("PCAP_SNAPLEN incorrect", f"Expected 12 bytes, got {config.PCAP_SNAPLEN}")
    
    # Test rotation interval
    if config.PCAP_ROTATION_INTERVAL == 60:
        results.add_pass("PCAP_ROTATION_INTERVAL correct", "Set to 60 seconds (1 minute) as required")
    else:
        results.add_warning("PCAP_ROTATION_INTERVAL non-standard", 
                          f"Expected 60 seconds, got {config.PCAP_ROTATION_INTERVAL}")
    
    # Test storage path exists
    if os.path.exists(config.PCAP_STORAGE_PATH):
        results.add_pass("PCAP_STORAGE_PATH exists", f"Path: {config.PCAP_STORAGE_PATH}")
    else:
        results.add_fail("PCAP_STORAGE_PATH missing", 
                        f"Directory not found: {config.PCAP_STORAGE_PATH}")
    
    # Test IP configuration
    try:
        socket.inet_aton(config.AP_IP)
        results.add_pass("AP_IP valid", f"IP: {config.AP_IP}")
    except socket.error:
        results.add_fail("AP_IP invalid", f"Invalid IP address: {config.AP_IP}")


def test_system_dependencies(results):
    """Test that required system dependencies are installed."""
    print("\n--- Testing System Dependencies ---")
    
    dependencies = {
        'hostapd': 'Access Point management',
        'dnsmasq': 'DHCP server',
        'tcpdump': 'Packet capture utility',
        'python3': 'Python interpreter'
    }
    
    for cmd, description in dependencies.items():
        try:
            result = subprocess.run(['which', cmd], 
                                  capture_output=True, 
                                  timeout=5)
            if result.returncode == 0:
                path = result.stdout.decode().strip()
                results.add_pass(f"{cmd} installed", f"{description} - {path}")
            else:
                results.add_fail(f"{cmd} missing", 
                               f"{description} - Install with: sudo apt-get install {cmd}")
        except Exception as e:
            results.add_fail(f"{cmd} check failed", str(e))


def test_python_dependencies(results):
    """Test that required Python packages are installed."""
    print("\n--- Testing Python Dependencies ---")
    
    packages = {
        'flask': 'Flask web framework',
        'scapy': 'Packet manipulation library',
        'netifaces': 'Network interface library'
    }
    
    for package, description in packages.items():
        try:
            __import__(package)
            results.add_pass(f"Python package '{package}' installed", description)
        except ImportError:
            results.add_fail(f"Python package '{package}' missing", 
                           f"{description} - Install with: pip install {package}")


def test_network_interface(results):
    """Test that the configured network interface exists."""
    print("\n--- Testing Network Interface ---")
    
    if config is None:
        results.add_warning("Network interface", "Cannot test - config module not loaded")
        return
    
    try:
        result = subprocess.run(['ip', 'link', 'show', config.AP_INTERFACE],
                              capture_output=True,
                              timeout=5)
        if result.returncode == 0:
            results.add_pass(f"Interface {config.AP_INTERFACE} exists", 
                           "Network interface is available")
        else:
            results.add_fail(f"Interface {config.AP_INTERFACE} not found",
                           f"Check interface name in config.py")
    except Exception as e:
        results.add_warning("Cannot check network interface", 
                          f"Error: {e} (may need root privileges)")


def test_permissions(results):
    """Test that necessary permissions are available."""
    print("\n--- Testing Permissions ---")
    
    # Check if running as root
    if os.geteuid() == 0:
        results.add_pass("Running as root", "Has necessary privileges for AP and packet capture")
    else:
        results.add_warning("Not running as root", 
                          "AP management and packet capture require root privileges")
    
    # Check storage directory is writable
    if config is None:
        results.add_warning("Storage permissions", "Cannot test - config module not loaded")
        return
        
    try:
        test_file = os.path.join(config.PCAP_STORAGE_PATH, '.test_write')
        with open(test_file, 'w') as f:
            f.write('test')
        os.remove(test_file)
        results.add_pass("PCAP storage writable", "Can write to storage directory")
    except Exception as e:
        results.add_fail("PCAP storage not writable", f"Error: {e}")


def test_host_detector_functionality(results):
    """Test HostDetector class functionality."""
    print("\n--- Testing HostDetector Functionality ---")
    
    if HostDetector is None:
        results.add_fail("HostDetector module", "Could not import HostDetector - check dependencies (scapy)")
        return
    
    try:
        detector = HostDetector()
        results.add_pass("HostDetector instantiation", "Object created successfully")
        
        # Test that initial state is correct
        hosts = detector.get_hosts()
        if hosts == []:
            results.add_pass("HostDetector initial state", "No hosts detected initially")
        else:
            results.add_warning("HostDetector initial state", 
                              f"Expected empty list, got {len(hosts)} hosts")
        
        # Test host tracking (without actual packets)
        # We can't test actual packet processing without root, but we can test the structure
        if hasattr(detector, 'hosts') and isinstance(detector.hosts, dict):
            results.add_pass("HostDetector data structures", "Internal structures initialized correctly")
        else:
            results.add_fail("HostDetector data structures", "Internal structures not properly initialized")
            
    except Exception as e:
        results.add_fail("HostDetector functionality", f"Error: {e}")


def test_flask_configuration(results):
    """Test Flask configuration."""
    print("\n--- Testing Flask Configuration ---")
    
    if config is None:
        results.add_warning("Flask configuration", "Cannot test - config module not loaded")
        return
    
    # Test port is not in use
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind((config.FLASK_HOST, config.FLASK_PORT))
        sock.close()
        results.add_pass(f"Port {config.FLASK_PORT} available", 
                       "Flask can bind to configured port")
    except socket.error:
        results.add_warning(f"Port {config.FLASK_PORT} in use", 
                          "Another process may be using this port")
    
    # Test Flask debug setting
    if not config.FLASK_DEBUG:
        results.add_pass("Flask debug mode", "Disabled (recommended for production)")
    else:
        results.add_warning("Flask debug mode", "Enabled (not recommended for production)")


def test_file_structure(results):
    """Test that all required files exist."""
    print("\n--- Testing File Structure ---")
    
    required_files = [
        'ap_recorder/__init__.py',
        'ap_recorder/ap_manager.py',
        'ap_recorder/traffic_recorder.py',
        'ap_recorder/host_detector.py',
        'ap_recorder/config.py',
        'flask_ui/__init__.py',
        'flask_ui/app.py',
        'flask_ui/routes.py',
        'flask_ui/templates/index.html',
        'flask_ui/templates/host_details.html',
        'requirements.txt',
        'README.md'
    ]
    
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    missing_files = []
    for file_path in required_files:
        full_path = os.path.join(project_root, file_path)
        if os.path.exists(full_path):
            pass  # Silent success for brevity
        else:
            missing_files.append(file_path)
    
    if not missing_files:
        results.add_pass("File structure complete", f"All {len(required_files)} required files present")
    else:
        results.add_fail("File structure incomplete", f"Missing files: {', '.join(missing_files)}")


def test_gitignore_configuration(results):
    """Test that .gitignore properly excludes PCAP files."""
    print("\n--- Testing Git Configuration ---")
    
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    gitignore_path = os.path.join(project_root, '.gitignore')
    
    if os.path.exists(gitignore_path):
        with open(gitignore_path, 'r') as f:
            content = f.read()
            
        if '*.pcap' in content and 'pcap_storage' in content:
            results.add_pass(".gitignore configured", "PCAP files will not be committed to git")
        else:
            results.add_fail(".gitignore incomplete", 
                           "PCAP files may be committed to git")
    else:
        results.add_fail(".gitignore missing", "No .gitignore file found")


def test_configuration_security(results):
    """Test security-related configuration."""
    print("\n--- Testing Security Configuration ---")
    
    if config is None:
        results.add_warning("Security configuration", "Cannot test - config module not loaded")
        return
    
    # Check if default password is still in use
    if config.AP_PASSWORD == "hostdetect123":
        results.add_warning("Default AP password in use", 
                          "Change the default password in config.py for security")
    else:
        results.add_pass("AP password customized", "Using non-default password")
    
    # Check if default SSID is still in use
    if config.AP_SSID == "HostDetection-AP":
        results.add_warning("Default AP SSID in use", 
                          "Consider customizing SSID in config.py")
    else:
        results.add_pass("AP SSID customized", "Using non-default SSID")


def main():
    """Run all pre-activation tests."""
    print("="*70)
    print("HostDetection Pre-Activation Test Suite")
    print("="*70)
    print("\nThis test suite validates:")
    print("1. Configuration settings are correct")
    print("2. Required dependencies are installed")
    print("3. System permissions are properly set")
    print("4. Core functionality works as expected")
    print("\n" + "="*70)
    
    # Report import errors if any
    if import_errors:
        print("\n⚠ MODULE IMPORT WARNINGS:")
        for error in import_errors:
            print(f"  - {error}")
        print("\nNote: Some tests will be skipped due to missing dependencies.")
        print("Run dependency tests to identify missing packages.\n")
    
    results = TestResults()
    
    # Run all test suites
    test_configuration_values(results)
    test_system_dependencies(results)
    test_python_dependencies(results)
    test_network_interface(results)
    test_permissions(results)
    test_host_detector_functionality(results)
    test_flask_configuration(results)
    test_file_structure(results)
    test_gitignore_configuration(results)
    test_configuration_security(results)
    
    # Print summary and return exit code
    success = results.print_summary()
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
