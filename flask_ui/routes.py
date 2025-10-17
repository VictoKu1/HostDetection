"""Flask routes and API endpoints."""

import os
from flask import render_template, jsonify, send_file, request
from flask_ui import app
from ap_recorder.ap_manager import APManager
from ap_recorder.traffic_recorder import TrafficRecorder
from ap_recorder.host_detector import HostDetector

# Initialize components
host_detector = HostDetector()
ap_manager = APManager()
traffic_recorder = TrafficRecorder(host_detector)


@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('index.html')


@app.route('/host/<mac_address>')
def host_details(mac_address):
    """Host details page."""
    return render_template('host_details.html', mac_address=mac_address)


# AP Management API
@app.route('/api/ap/start', methods=['POST'])
def start_ap():
    """Start the access point."""
    result = ap_manager.start()
    return jsonify(result)


@app.route('/api/ap/stop', methods=['POST'])
def stop_ap():
    """Stop the access point."""
    result = ap_manager.stop()
    return jsonify(result)


@app.route('/api/ap/status', methods=['GET'])
def ap_status():
    """Get AP status."""
    status = ap_manager.get_status()
    return jsonify(status)


# Recording API
@app.route('/api/recording/start', methods=['POST'])
def start_recording():
    """Start traffic recording."""
    result = traffic_recorder.start()
    return jsonify(result)


@app.route('/api/recording/stop', methods=['POST'])
def stop_recording():
    """Stop traffic recording."""
    result = traffic_recorder.stop()
    return jsonify(result)


@app.route('/api/recording/status', methods=['GET'])
def recording_status():
    """Get recording status."""
    status = traffic_recorder.get_status()
    return jsonify(status)


# Host Management API
@app.route('/api/hosts', methods=['GET'])
def list_hosts():
    """List all detected hosts."""
    hosts = host_detector.get_hosts()
    return jsonify(hosts)


@app.route('/api/host/<mac_address>', methods=['GET'])
def get_host(mac_address):
    """Get details for a specific host."""
    host = host_detector.get_host(mac_address)
    if host:
        return jsonify(host)
    else:
        return jsonify({"error": "Host not found"}), 404


@app.route('/api/host/<mac_address>/pcaps', methods=['GET'])
def get_host_pcaps(mac_address):
    """Get list of PCAP files for a host."""
    pcaps = traffic_recorder.get_host_pcaps(mac_address)
    return jsonify(pcaps)


@app.route('/api/pcap/<path:filename>', methods=['GET'])
def download_pcap(filename):
    """Download a PCAP file."""
    # Security: only allow files from pcap_storage directory
    from ap_recorder.config import PCAP_STORAGE_PATH
    file_path = os.path.abspath(os.path.join(PCAP_STORAGE_PATH, filename))
    storage_path = os.path.abspath(PCAP_STORAGE_PATH)
    # Verify file exists and is within storage path
    if os.path.exists(file_path) and os.path.commonpath([file_path, storage_path]) == storage_path:
        return send_file(file_path, as_attachment=True, download_name=os.path.basename(filename))
    else:
        return jsonify({"error": "File not found"}), 404


@app.route('/api/system/status', methods=['GET'])
def system_status():
    """Get overall system status."""
    return jsonify({
        "ap": ap_manager.get_status(),
        "recording": traffic_recorder.get_status(),
        "host_count": len(host_detector.get_hosts())
    })
