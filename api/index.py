import os
import sys

# Ensure both project root and api dir are in Python sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)

for path in [PROJECT_ROOT, CURRENT_DIR, os.getcwd()]:
    if path and path not in sys.path:
        sys.path.insert(0, path)

try:
    from backend.app import app as flask_app

    class VercelPathMiddleware:
        """
        WSGI middleware that restores the real request path when Vercel rewrites
        forward requests to /api/index.py or /api/index instead of the actual user URL.
        """
        def __init__(self, wsgi_app):
            self.wsgi_app = wsgi_app

        def __call__(self, environ, start_response):
            matched = environ.get("HTTP_X_MATCHED_PATH") or environ.get("HTTP_X_FORWARDED_URI")
            if matched:
                environ["PATH_INFO"] = matched.split("?")[0]
            else:
                p = environ.get("PATH_INFO", "")
                if p in ("/api/index.py", "/api/index", "/api/"):
                    environ["PATH_INFO"] = "/"
                elif p.startswith("/api/index.py/"):
                    environ["PATH_INFO"] = p[len("/api/index.py"):]
                elif p.startswith("/api/index/"):
                    environ["PATH_INFO"] = p[len("/api/index"):]

            return self.wsgi_app(environ, start_response)

    app = VercelPathMiddleware(flask_app)

except Exception as e:
    import traceback
    err_msg = traceback.format_exc()
    from flask import Flask
    app = Flask(__name__)

    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def catch_all(path):
        return f"<div style='background:#18181b;color:#f87171;padding:24px;font-family:monospace;border-radius:8px;'><h2 style='color:#ef4444;'>Vercel Python Startup Error</h2><pre style='white-space:pre-wrap;line-height:1.5;'>{err_msg}</pre></div>", 500
