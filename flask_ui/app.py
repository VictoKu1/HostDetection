"""Main Flask application entry point."""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask_ui import app
from ap_recorder.config import FLASK_HOST, FLASK_PORT, FLASK_DEBUG

if __name__ == '__main__':
    print(f"Starting HostDetection Flask UI on http://{FLASK_HOST}:{FLASK_PORT}")
    print("Note: This application requires root privileges for AP and packet capture")
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)
