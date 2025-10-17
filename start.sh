#!/bin/bash
# HostDetection Startup Script
# This script helps start the HostDetection system

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo -e "${GREEN}=== HostDetection Startup Script ===${NC}\n"

# Check if running with sudo
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}ERROR: This script must be run with sudo${NC}"
    echo -e "Usage: sudo ./start.sh"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment not found.${NC}"
    echo -e "${RED}ERROR: Please create the virtual environment first as a non-root user:${NC}"
    echo -e "  python3 -m venv venv"
    echo -e "  source venv/bin/activate"
    echo -e "  pip install -r requirements.txt"
    echo -e "\nThen run this script again with sudo."
    exit 1
fi

# Activate virtual environment and install dependencies
echo -e "\n${YELLOW}Checking dependencies...${NC}"
source venv/bin/activate

# Check if all dependencies are installed
DEPS_OK=true
if ! python3 -c "import flask" 2>/dev/null; then
    echo -e "${RED}✗ Flask is not installed${NC}"
    DEPS_OK=false
fi
if ! python3 -c "import scapy" 2>/dev/null; then
    echo -e "${RED}✗ Scapy is not installed${NC}"
    DEPS_OK=false
fi
if ! python3 -c "import netifaces" 2>/dev/null; then
    echo -e "${RED}✗ Netifaces is not installed${NC}"
    DEPS_OK=false
fi

if [ "$DEPS_OK" = false ]; then
    echo -e "\n${YELLOW}Some dependencies are missing. Please install them:${NC}"
    echo -e "  source venv/bin/activate"
    echo -e "  pip install -r requirements.txt"
    exit 1
else
    echo -e "${GREEN}✓ All Python dependencies are installed${NC}"
fi

# Check if required system packages are installed
echo -e "\n${YELLOW}Checking system dependencies...${NC}"

check_package() {
    if ! command -v $1 &> /dev/null; then
        echo -e "${RED}✗ $1 is not installed${NC}"
        echo -e "  Install with: sudo apt-get install -y $2"
        return 1
    else
        echo -e "${GREEN}✓ $1 is installed${NC}"
        return 0
    fi
}

ALL_DEPS_OK=true
check_package "hostapd" "hostapd" || ALL_DEPS_OK=false
check_package "dnsmasq" "dnsmasq" || ALL_DEPS_OK=false
check_package "tcpdump" "tcpdump" || ALL_DEPS_OK=false

if [ "$ALL_DEPS_OK" = false ]; then
    echo -e "\n${RED}ERROR: Missing system dependencies. Please install them first.${NC}"
    exit 1
fi

# Create pcap_storage directory if it doesn't exist
mkdir -p pcap_storage

# WiFi AP Scanner Option
echo -e "\n${GREEN}=== WiFi AP Scanner ===${NC}"
echo -e "Would you like to scan for available WiFi APs and clone their settings?"
echo -e "This allows you to make your AP look like an existing network."
echo -e "${YELLOW}(yes/no, default: no):${NC} \c"
read -r SCAN_WIFI

if [[ "$SCAN_WIFI" =~ ^[Yy]([Ee][Ss])?$ ]]; then
    echo -e "\n${YELLOW}Launching WiFi scanner...${NC}"
    venv/bin/python -m ap_recorder.wifi_scanner
    echo -e "\n${YELLOW}Press Enter to continue with starting HostDetection...${NC}"
    read -r
fi

# Display configuration
echo -e "\n${GREEN}=== Configuration ===${NC}"
echo "Storage path: $(pwd)/pcap_storage"
echo ""

# Start the Flask application
echo -e "${GREEN}=== Starting HostDetection ===${NC}"
echo -e "${YELLOW}Flask UI will be available at: http://0.0.0.0:5000${NC}"
echo -e "${YELLOW}Press Ctrl+C to stop${NC}\n"

# Trap Ctrl+C for clean shutdown
trap 'echo -e "\n${YELLOW}Shutting down HostDetection...${NC}"; exit 0' INT TERM

# Run with the virtual environment's Python
venv/bin/python flask_ui/app.py
