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
from werkzeug.utils import secure_filename

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'host_detection_secret_key_2023'
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024  # 200MB upload limit

# Directory for storing PCAP records
RECORDS_DIR = os.path.join(os.getcwd(), 'records')
os.makedirs(RECORDS_DIR, exist_ok=True)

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
        # Get interface from request data
        data = request.get_json() or {}
        interface = data.get('interface', None)
        
        # Initialize packet capturer for 1 minute with specified interface
        current_capturer = PacketCapture(interface=interface, duration=60)
        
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
                
                # Save packets into 'records' with timestamped filename
                saved_path = current_capturer.save_capture()
                # No alias copy to latest_capture.pcap to avoid duplicate files
            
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

@app.route('/api/list_interfaces')
def list_interfaces():
    """List available network interfaces."""
    try:
        # Create a temporary capturer just to list interfaces
        temp_capturer = PacketCapture()
        interfaces = temp_capturer.list_interfaces()
        
        return jsonify({
            "success": True,
            "interfaces": interfaces,
            "message": f"Found {len(interfaces)} network interfaces"
        })
    except Exception as e:
        logger.error(f"Error listing interfaces: {e}")
        return jsonify({
            "success": False,
            "message": f"Error: {str(e)}"
        })

@app.route('/api/detect_hosts', methods=['POST'])
def detect_hosts():
    """Detect hosts from a specific PCAP file or the latest in records."""
    global current_detector
    
    try:
        data = request.get_json() or {}
        pcap_filename = data.get('pcap_file')
        
        # Determine the pcap path
        if pcap_filename:
            # Security checks
            if '..' in pcap_filename or '/' in pcap_filename or '\\' in pcap_filename:
                return jsonify({"success": False, "message": "Invalid filename"})
            if not pcap_filename.lower().endswith('.pcap'):
                return jsonify({"success": False, "message": "Only PCAP files can be analyzed"})
            pcap_path = os.path.join(RECORDS_DIR, pcap_filename)
            if not os.path.exists(pcap_path):
                return jsonify({
                    "success": False,
                    "message": f"PCAP file '{pcap_filename}' not found in records."
                })
        else:
            # Use the most recent PCAP in records
            os.makedirs(RECORDS_DIR, exist_ok=True)
            candidates = [
                os.path.join(RECORDS_DIR, f)
                for f in os.listdir(RECORDS_DIR)
                if f.lower().endswith('.pcap')
            ]
            if not candidates:
                return jsonify({
                    "success": False,
                    "message": "No PCAP files found in records. Please capture traffic first."
                })
            pcap_path = max(candidates, key=os.path.getmtime)
            pcap_filename = os.path.basename(pcap_path)
        
        # Analyze the capture
        current_detector = HostDetector()
        hosts = current_detector.analyze_pcap_file(pcap_path)
        
        # Save results (JSON) under records/, named per pcap
        base_name = os.path.splitext(pcap_filename)[0]
        results_filename = f"{base_name}_hosts.json"
        results_path = os.path.join(RECORDS_DIR, results_filename)
        # Save per-PCAP results
        current_detector.save_hosts_json(results_path)
        # Also update the global latest results used by /visualize and downloads (under records)
        try:
            current_detector.save_hosts_json(os.path.join(RECORDS_DIR, "latest_hosts.json"))
        except Exception as e:
            logger.warning(f"Failed to update latest_hosts.json: {e}")
        host_data = current_detector.get_hosts_dict()
        
        return jsonify({
            "success": True,
            "message": f"Detected {len(hosts)} hosts from {pcap_filename}",
            "data": host_data,
            "source_file": pcap_filename,
            "results_file": results_filename
        })
    except Exception as e:
        logger.error(f"Error detecting hosts: {e}")
        return jsonify({"success": False, "message": f"Error: {str(e)}"})

@app.route('/api/get_hosts')
def get_hosts():
    """Get the latest host detection results."""
    try:
        latest_path = os.path.join(RECORDS_DIR, "latest_hosts.json")
        if os.path.exists(latest_path):
            with open(latest_path, 'r') as f:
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
        latest_path = os.path.join(RECORDS_DIR, "latest_hosts.json")
        if os.path.exists(latest_path):
            return send_from_directory(
                RECORDS_DIR,
                "latest_hosts.json",
                as_attachment=True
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

@app.route('/api/list_pcaps')
def list_pcaps():
    """List all PCAP files in the records directory."""
    try:
        pcap_files = []
        os.makedirs(RECORDS_DIR, exist_ok=True)
        
        # Look for .pcap files in the records directory
        for filename in os.listdir(RECORDS_DIR):
            if filename.lower().endswith('.pcap'):
                filepath = os.path.join(RECORDS_DIR, filename)
                file_stats = os.stat(filepath)
                
                # Get file info
                file_info = {
                    'filename': filename,
                    'size': file_stats.st_size,
                    'size_mb': round(file_stats.st_size / (1024 * 1024), 2),
                    'created': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(file_stats.st_ctime)),
                    'modified': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(file_stats.st_mtime)),
                    'modified_ts': file_stats.st_mtime,
                    'is_latest': False,
                    'is_newest': False
                }
                
                # Try to get packet count (this might be slow for large files)
                try:
                    from scapy.all import rdpcap
                    packets = rdpcap(filepath)
                    file_info['packet_count'] = len(packets)
                except Exception:
                    file_info['packet_count'] = 'Unknown'
                
                pcap_files.append(file_info)
        
        # Sort by modification time (newest first)
        pcap_files.sort(key=lambda x: x.get('modified_ts', 0), reverse=True)

        # Mark the newest capture (by modification time) as both latest and newest for display
        newest_real = pcap_files[0] if pcap_files else None
        if newest_real:
            newest_real['is_newest'] = True
            newest_real['is_latest'] = True
        
        return jsonify({
            "success": True,
            "pcap_files": pcap_files,
            "total_files": len(pcap_files),
            "message": f"Found {len(pcap_files)} PCAP files in records"
        })
        
    except Exception as e:
        logger.error(f"Error listing PCAP files: {e}")
        return jsonify({
            "success": False,
            "message": f"Error: {str(e)}"
        })

def _delete_pcap_common(filename: str):
    # Security check - ensure filename doesn't contain path traversal
    if not filename:
        return jsonify({"success": False, "message": "Filename is required"})
    if '..' in filename or '/' in filename or '\\' in filename:
        return jsonify({"success": False, "message": "Invalid filename"})
    if not filename.lower().endswith('.pcap'):
        return jsonify({"success": False, "message": "Only PCAP files can be deleted"})

    filepath = os.path.join(RECORDS_DIR, filename)
    if not os.path.exists(filepath):
        return jsonify({"success": False, "message": "File not found"})

    try:
        os.remove(filepath)
        logger.info(f"Deleted PCAP file: {filename}")
        return jsonify({"success": True, "message": f"Successfully deleted {filename}"})
    except Exception as e:
        logger.error(f"Error deleting PCAP file '{filename}': {e}")
        return jsonify({"success": False, "message": f"Error: {str(e)}"})

@app.route('/api/delete_pcap', methods=['DELETE', 'POST'])
def delete_pcap():
    """Delete a specific PCAP file (supports DELETE and POST)."""
    try:
        filename = None
        # Prefer JSON body
        if request.is_json:
            data = request.get_json(silent=True) or {}
            filename = data.get('filename')
        # Fallback to form or query
        if not filename:
            filename = request.form.get('filename') or request.args.get('filename')

        return _delete_pcap_common(filename)
    except Exception as e:
        logger.error(f"Error deleting PCAP file: {e}")
        return jsonify({"success": False, "message": f"Error: {str(e)}"})

@app.route('/api/delete_pcap/<path:filename>', methods=['DELETE', 'POST'])
def delete_pcap_path(filename):
    """Delete by path segment for clients that prefer URL param."""
    return _delete_pcap_common(filename)

@app.route('/api/download_pcap/<filename>')
def download_pcap(filename):
    """Download a specific PCAP file."""
    try:
        # Security check
        if '..' in filename or '/' in filename or '\\' in filename:
            return jsonify({
                "success": False,
                "message": "Invalid filename"
            }), 400
        
        if not filename.lower().endswith('.pcap'):
            return jsonify({
                "success": False,
                "message": "Only PCAP files can be downloaded"
            }), 400
        
        filepath = os.path.join(RECORDS_DIR, filename)
        
        if not os.path.exists(filepath):
            return jsonify({
                "success": False,
                "message": "File not found"
            }), 404
        
        return send_from_directory(
            RECORDS_DIR,
            filename,
            as_attachment=True
        )
        
    except Exception as e:
        logger.error(f"Error downloading PCAP file: {e}")
        return jsonify({
            "success": False,
            "message": f"Error: {str(e)}"
        }), 500

@app.route('/api/upload_pcap', methods=['POST'])
def upload_pcap():
    """Upload a PCAP file and save it into records with a safe, timestamped name."""
    try:
        if 'file' not in request.files:
            return jsonify({"success": False, "message": "No file part in request"}), 400

        file = request.files['file']
        if not file or file.filename == '':
            return jsonify({"success": False, "message": "No file selected"}), 400

        filename = secure_filename(file.filename)
        if not filename.lower().endswith('.pcap'):
            return jsonify({"success": False, "message": "Only .pcap files are supported"}), 400

        # Ensure records dir
        os.makedirs(RECORDS_DIR, exist_ok=True)

        # Build timestamped filename to avoid collisions
        base, _ = os.path.splitext(filename)
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        saved_name = f"{base}_{timestamp}.pcap"
        saved_path = os.path.join(RECORDS_DIR, saved_name)

        file.save(saved_path)

        return jsonify({
            "success": True,
            "message": f"Uploaded PCAP as {saved_name}",
            "filename": saved_name
        })
    except Exception as e:
        logger.error(f"Error uploading PCAP: {e}")
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500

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
    os.makedirs(RECORDS_DIR, exist_ok=True)
    
    system = platform.system()
    print("Host Detection System Starting...")
    
    if system == 'Windows':
        print("Note: For full functionality, run Command Prompt as Administrator to enable promiscuous mode")
    else:
        print("Note: For full functionality, run with sudo to enable promiscuous mode")
    
    print("Access the web interface at: http://localhost:5000")
    
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)