import os
import sys

# Ensure both project root and api dir are in Python sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)

for path in [PROJECT_ROOT, CURRENT_DIR, os.getcwd()]:
    if path and path not in sys.path:
        sys.path.insert(0, path)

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
        return f"<div style='background:#18181b;color:#f87171;padding:24px;font-family:monospace;border-radius:8px;'><h2 style='color:#ef4444;'>Vercel Python Startup Error</h2><pre style='white-space:pre-wrap;line-height:1.5;'>{err_msg}</pre></div>", 500

if __name__ == "__main__":
    app.run()
