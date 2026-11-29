"""
server.py — Main Entrypoint for OxySense Web Dashboard.
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

try:
    from backend.app import app
except Exception as e:
    import traceback
    err_msg = traceback.format_exc()
    from flask import Flask
    app = Flask(__name__)

    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def catch_all(path):
        return f"<div style='background:#18181b;color:#f87171;padding:24px;font-family:monospace;border-radius:8px;'><h2 style='color:#ef4444;'>OxySense Server Startup Error</h2><pre style='white-space:pre-wrap;line-height:1.5;'>{err_msg}</pre></div>", 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("=" * 66)
    print("  OxySense -- Smart Oxygen Cylinder Monitoring Dashboard")
    print(f"  Live at: http://localhost:{port}")
    print("=" * 66)
    app.run(host="0.0.0.0", port=port, debug=False)
