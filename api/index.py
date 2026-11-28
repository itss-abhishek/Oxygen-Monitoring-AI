import os
import sys

# Ensure project root is in Python sys.path for backend imports
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

try:
    from backend.app import app
except Exception as e:
    import traceback
    err_trace = traceback.format_exc()
    from flask import Flask
    app = Flask(__name__)
    
    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def catch_all(path):
        return f"<div style='background:#111;color:#f87171;padding:24px;font-family:monospace;font-size:14px;border-radius:8px;'><h2>Vercel Startup Exception</h2><pre>{err_trace}</pre></div>", 500

if __name__ == "__main__":
    app.run()
