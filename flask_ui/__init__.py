"""Flask UI for HostDetection system."""

from flask import Flask

app = Flask(__name__)

from . import routes
