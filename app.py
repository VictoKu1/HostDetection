#!/usr/bin/env python3
"""
Flask web application for Host Detection System.
Provides web interface for packet capture, host detection, and visualization.
Cross-platform compatible for Linux, Mac, and Windows.
"""

import os
import json
import threading
import time
import platform
from flask import Flask, render_template, jsonify, request, send_from_directory
from packet_capture import PacketCapture
from host_detection import HostDetector
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'host_detection_secret_key_2023'

# Global variables to track capture state
current_capturer = None
current_detector = HostDetector()
capture_status = {"running": False, "progress": 0, "message": "Ready"}

@app.route('/')
def index():
    """Main page with control buttons."""
    return render_template('index.html')

@app.route('/api/start_capture', methods=['POST'])
def start_capture():
    """Start 1-minute packet capture."""
    global current_capturer, capture_status
    
    if capture_status["running"]:
        return jsonify({"success": False, "message": "Capture already running"})
    
    try:
        # Initialize packet capturer for 1 minute
        current_capturer = PacketCapture(duration=60)
        
        # Start capture in background
        success = current_capturer.start_capture()
        
        if success:
            capture_status = {"running": True, "progress": 0, "message": "Starting capture..."}
            
            # Start monitoring thread
            def monitor_capture():
                global capture_status
                start_time = time.time()
                
                while current_capturer.is_capture_running():
                    elapsed = time.time() - start_time
                    progress = min(int((elapsed / 60) * 100), 100)
                    capture_status["progress"] = progress
                    capture_status["message"] = f"Capturing... {progress}% complete"
                    time.sleep(1)
                
                # Capture completed
                capture_status["running"] = False
                capture_status["progress"] = 100
                capture_status["message"] = f"Capture completed. {len(current_capturer.get_packets())} packets captured."
                
                # Save packets
                current_capturer.save_capture("latest_capture.pcap")
            
            threading.Thread(target=monitor_capture, daemon=True).start()
            
            return jsonify({
                "success": True, 
                "message": "Packet capture started for 60 seconds"
            })
        else:
            return jsonify({
                "success": False, 
                "message": "Failed to start capture"
            })
            
    except Exception as e:
        logger.error(f"Error starting capture: {e}")
        return jsonify({
            "success": False, 
            "message": f"Error: {str(e)}"
        })

@app.route('/api/capture_status')
def capture_status_api():
    """Get current capture status."""
    return jsonify(capture_status)

@app.route('/api/detect_hosts', methods=['POST'])
def detect_hosts():
    """Detect hosts from the latest capture."""
    global current_detector
    
    try:
        # Check if we have a recent capture file
        if not os.path.exists("latest_capture.pcap"):
            return jsonify({
                "success": False, 
                "message": "No capture file found. Please capture traffic first."
            })
        
        # Analyze the capture
        current_detector = HostDetector()
        hosts = current_detector.analyze_pcap_file("latest_capture.pcap")
        
        # Save results
        current_detector.save_hosts_json("latest_hosts.json")
        
        host_data = current_detector.get_hosts_dict()
        
        return jsonify({
            "success": True,
            "message": f"Detected {len(hosts)} hosts",
            "data": host_data
        })
        
    except Exception as e:
        logger.error(f"Error detecting hosts: {e}")
        return jsonify({
            "success": False, 
            "message": f"Error: {str(e)}"
        })

@app.route('/api/get_hosts')
def get_hosts():
    """Get the latest host detection results."""
    try:
        if os.path.exists("latest_hosts.json"):
            with open("latest_hosts.json", 'r') as f:
                data = json.load(f)
            return jsonify({"success": True, "data": data})
        else:
            return jsonify({
                "success": False, 
                "message": "No host data found. Please detect hosts first."
            })
    except Exception as e:
        return jsonify({
            "success": False, 
            "message": f"Error: {str(e)}"
        })

@app.route('/api/download_results')
def download_results():
    """Download the latest results as JSON."""
    try:
        if os.path.exists("latest_hosts.json"):
            return send_from_directory(
                directory=os.getcwd(),
                path="latest_hosts.json",
                as_attachment=True,
                download_name=f"host_detection_results_{int(time.time())}.json"
            )
        else:
            return jsonify({
                "success": False,
                "message": "No results file found"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error: {str(e)}"
        }), 500

@app.route('/visualize')
def visualize():
    """Host visualization page."""
    return render_template('visualize.html')

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    
    system = platform.system()
    print("Host Detection System Starting...")
    
    if system == 'Windows':
        print("Note: For full functionality, run Command Prompt as Administrator to enable promiscuous mode")
    else:
        print("Note: For full functionality, run with sudo to enable promiscuous mode")
    
    print("Access the web interface at: http://localhost:5000")
    
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)