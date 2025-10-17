"""Access Point Manager - Manages WiFi AP creation and control."""

import subprocess
import os
import time
from . import config


class APManager:
    """Manages the WiFi Access Point."""
    
    def __init__(self):
        self.is_running = False
        self.hostapd_config_path = "/tmp/hostapd.conf"
        self.dnsmasq_config_path = "/tmp/dnsmasq.conf"
        self.hostapd_process = None
        self.dnsmasq_process = None
    
    def _create_hostapd_config(self):
        """Create hostapd configuration file."""
        config_content = f"""interface={config.AP_INTERFACE}
driver=nl80211
ssid={config.AP_SSID}
hw_mode=g
channel={config.AP_CHANNEL}
wmm_enabled=0
macaddr_acl=0
auth_algs=1
ignore_broadcast_ssid=0
wpa=2
wpa_passphrase={config.AP_PASSWORD}
wpa_key_mgmt=WPA-PSK
wpa_pairwise=TKIP
rsn_pairwise=CCMP
"""
        with open(self.hostapd_config_path, 'w') as f:
            f.write(config_content)
    
    def _create_dnsmasq_config(self):
        """Create dnsmasq configuration file."""
        config_content = f"""interface={config.AP_INTERFACE}
dhcp-range={config.AP_DHCP_RANGE_START},{config.AP_DHCP_RANGE_END},255.255.255.0,24h
domain=wlan
address=/gw.wlan/{config.AP_IP}
"""
        with open(self.dnsmasq_config_path, 'w') as f:
            f.write(config_content)
    
    def start(self):
        """Start the Access Point."""
        if self.is_running:
            return {"success": False, "message": "AP is already running"}
        
        try:
            # Stop network manager from managing the interface
            subprocess.run(['sudo', 'nmcli', 'dev', 'set', config.AP_INTERFACE, 'managed', 'no'],
                         capture_output=True, timeout=10)
            
            # Bring interface down
            subprocess.run(['sudo', 'ip', 'link', 'set', config.AP_INTERFACE, 'down'],
                         check=True, capture_output=True, timeout=10)
            
            # Set interface up
            subprocess.run(['sudo', 'ip', 'link', 'set', config.AP_INTERFACE, 'up'],
                         check=True, capture_output=True, timeout=10)
            
            # Assign IP address
            subprocess.run(['sudo', 'ip', 'addr', 'flush', 'dev', config.AP_INTERFACE],
                         check=True, capture_output=True, timeout=10)
            subprocess.run(['sudo', 'ip', 'addr', 'add', f'{config.AP_IP}/24', 'dev', config.AP_INTERFACE],
                         check=True, capture_output=True, timeout=10)
            
            # Create configuration files
            self._create_hostapd_config()
            self._create_dnsmasq_config()
            
            # Stop any existing instances
            subprocess.run(['sudo', 'killall', 'hostapd'], capture_output=True)
            subprocess.run(['sudo', 'killall', 'dnsmasq'], capture_output=True)
            time.sleep(1)
            
            # Start dnsmasq
            subprocess.Popen(['sudo', 'dnsmasq', '-C', self.dnsmasq_config_path, '-d'],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Start hostapd
            subprocess.Popen(['sudo', 'hostapd', self.hostapd_config_path],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            time.sleep(2)
            self.is_running = True
            
            return {"success": True, "message": "AP started successfully"}
            
        except subprocess.CalledProcessError as e:
            return {"success": False, "message": f"Failed to start AP: {str(e)}"}
        except Exception as e:
            return {"success": False, "message": f"Error starting AP: {str(e)}"}
    
    def stop(self):
        """Stop the Access Point."""
        if not self.is_running:
            return {"success": False, "message": "AP is not running"}
        
        try:
            # Stop hostapd and dnsmasq
            subprocess.run(['sudo', 'killall', 'hostapd'], capture_output=True)
            subprocess.run(['sudo', 'killall', 'dnsmasq'], capture_output=True)
            
            # Bring interface down
            subprocess.run(['sudo', 'ip', 'link', 'set', config.AP_INTERFACE, 'down'],
                         capture_output=True, timeout=10)
            
            # Restore network manager management
            subprocess.run(['sudo', 'nmcli', 'dev', 'set', config.AP_INTERFACE, 'managed', 'yes'],
                         capture_output=True, timeout=10)
            
            self.is_running = False
            
            return {"success": True, "message": "AP stopped successfully"}
            
        except Exception as e:
            return {"success": False, "message": f"Error stopping AP: {str(e)}"}
    
    def get_status(self):
        """Get the current status of the AP."""
        return {
            "running": self.is_running,
            "ssid": config.AP_SSID if self.is_running else None,
            "interface": config.AP_INTERFACE,
            "ip": config.AP_IP if self.is_running else None
        }
