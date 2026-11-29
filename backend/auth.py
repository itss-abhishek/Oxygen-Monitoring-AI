"""
backend/auth.py — Authentication, Authorization, Institutional Policy, and OTP Engine
IoT-Enabled Smart Oxygen Cylinder Monitoring System with AI-Driven Healthcare Recommendations.
"""

import os
import re
import time
import secrets
import hashlib
import hmac
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from functools import wraps
from flask import jsonify, session, request
from backend.models import User, UserSession, db

ALLOWED_DOMAIN = "@iilm.edu"
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@iilm\.edu$", re.IGNORECASE)
GENERAL_EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
SESSION_COOKIE_NAME = "oxysense_session_token"

# In-memory rate limiting stores
# Structure: { key: [timestamps] }
_RATE_LIMIT_STORE = {
    "otp_request": {},
    "login_failed": {}
}


def is_rate_limited(bucket: str, key: str, max_requests: int, window_seconds: int) -> bool:
    """Sliding-window rate limiter."""
    now = time.time()
    store = _RATE_LIMIT_STORE.setdefault(bucket, {})
    timestamps = store.get(key, [])
    # Filter out timestamps outside window
    timestamps = [t for t in timestamps if now - t < window_seconds]
    if len(timestamps) >= max_requests:
        store[key] = timestamps
        return True
    timestamps.append(now)
    store[key] = timestamps
    return False


def validate_email(email: str) -> bool:
    """Validates standard email address format (Gmail, institutional, etc.)."""
    if not email or not isinstance(email, str):
        return False
    email = email.strip().lower()
    return bool(GENERAL_EMAIL_REGEX.match(email)) and len(email) <= 120


def validate_institutional_email(email: str) -> bool:
    """Enforces registration strictly for emails ending with @iilm.edu."""
    if not email or not isinstance(email, str):
        return False
    email = email.strip().lower()
    return bool(EMAIL_REGEX.match(email))


def generate_secure_otp() -> str:
    """Generates a cryptographically strong 6-digit numeric OTP."""
    return f"{secrets.randbelow(900000) + 100000}"


def hash_otp_hmac(otp: str, secret_key: str = None) -> str:
    """Hashes OTP using HMAC-SHA256 with server-side secret."""
    secret = (secret_key or os.environ.get("SESSION_SECRET") or os.environ.get("FLASK_SECRET_KEY") or "oxysense-otp-secret-salt-2026").encode("utf-8")
    return hmac.new(secret, str(otp).strip().encode("utf-8"), hashlib.sha256).hexdigest()


def hash_otp(otp: str, secret_key: str = None) -> str:
    """HMAC-SHA256 hash wrapper preserving backward compatibility."""
    return hash_otp_hmac(otp, secret_key)


def verify_otp_hmac(otp: str, stored_hash: str, secret_key: str = None) -> bool:
    """Constant-time verification of OTP against stored HMAC-SHA256 hash."""
    computed_hmac = hash_otp_hmac(otp, secret_key)
    # Also support legacy sha256 salt comparison if stored hash was created previously
    secret = secret_key or os.environ.get("FLASK_SECRET_KEY", "oxysense-otp-secret-salt-2026")
    legacy_hash = hashlib.sha256(f"{otp}:{secret}".encode("utf-8")).hexdigest()
    return secrets.compare_digest(computed_hmac, stored_hash) or secrets.compare_digest(legacy_hash, stored_hash)


def verify_otp_hash(otp: str, stored_hash: str, secret_key: str = None) -> bool:
    """Constant-time verification wrapper."""
    return verify_otp_hmac(otp, stored_hash, secret_key)


def send_resend_otp_email(to_email: str, otp_code: str, is_new_user: bool = False) -> tuple[bool, str]:
    """
    Dispatches a single-use 6-digit OTP via Resend transactional email API.
    Never logs the raw OTP value.
    Returns (success: bool, status_message: str).
    """
    api_key = os.environ.get("RESEND_API_KEY")
    from_email = os.environ.get("RESEND_FROM_EMAIL", "OxySense <onboarding@resend.dev>")

    if not api_key:
        print(f"[OxySense Auth] RESEND_API_KEY not configured. Falling back to SMTP or simulation.")
        return False, "RESEND_API_KEY is not configured in server environment."

    action_title = "Welcome to OxySense — Verify Your Account" if is_new_user else "Sign In to OxySense"
    html_content = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; max-width: 520px; margin: 0 auto; padding: 32px 24px; background: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0;">
      <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 24px;">
        <span style="font-size: 22px; font-weight: 800; color: #0f172a;">OxySense</span>
      </div>
      <h2 style="font-size: 20px; font-weight: 700; color: #0f172a; margin-bottom: 8px;">{action_title}</h2>
      <p style="font-size: 14px; color: #64748b; line-height: 1.5; margin-bottom: 24px;">
        Use the 6-digit code below to complete your authentication. This code expires in <strong>5 minutes</strong>.
      </p>
      <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 18px; text-align: center; margin-bottom: 24px;">
        <span style="font-family: 'Courier New', Courier, monospace; font-size: 32px; font-weight: 800; letter-spacing: 8px; color: #0d9488;">{otp_code}</span>
      </div>
      <p style="font-size: 12px; color: #94a3b8; line-height: 1.4; margin-top: 24px; border-top: 1px solid #f1f5f9; padding-top: 16px;">
        If you did not request this verification code, please ignore this email. Never share this code with anyone.
      </p>
    </div>
    """

    payload = {
        "from": from_email,
        "to": [to_email],
        "subject": f"Your OxySense Verification Code: {otp_code}",
        "html": html_content
    }

    try:
        import requests
        resp = requests.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=8
        )
        if resp.status_code in (200, 201):
            return True, "Verification email dispatched successfully via Resend."
        err_snippet = resp.text[:150]
        print(f"[OxySense Auth] Resend API error ({resp.status_code}): {err_snippet}")
        return False, f"Resend API error: HTTP {resp.status_code}"
    except Exception as ex:
        print(f"[OxySense Auth] Resend connection exception: {type(ex).__name__}")
        return False, "Failed to connect to Resend API service."


def create_server_session(user_id: int, req=None) -> str:
    """Creates a genuine database-backed server session with 24h expiry."""
    token = secrets.token_urlsafe(32)
    ip = None
    ua = None
    if req:
        ip = (req.headers.get("X-Forwarded-For") or "").split(",")[0].strip() or req.remote_addr
        ua = (req.headers.get("User-Agent") or "")[:250]
    sess = UserSession(
        session_token=token,
        user_id=user_id,
        ip_address=ip,
        user_agent=ua,
        created_at=datetime.utcnow(),
        expires_at=datetime.utcnow() + timedelta(days=1),
        is_revoked=False
    )
    db.session.add(sess)
    db.session.commit()
    return token


def get_current_user(req=None):
    """
    Retrieves authenticated user strictly from active server session or signed cookie fallback.
    """
    token = None
    if req:
        token = req.cookies.get(SESSION_COOKIE_NAME)
    if not token:
        try:
            token = request.cookies.get(SESSION_COOKIE_NAME)
        except Exception:
            pass

    if token:
        sess = UserSession.query.filter_by(session_token=token, is_revoked=False).first()
        if sess and sess.is_valid():
            return User.query.filter_by(id=sess.user_id, status="ACTIVE").first()

    # Fallback to Flask session for test client compatibility
    try:
        uid = session.get("user_id")
        if uid:
            return User.query.filter_by(id=uid, status="ACTIVE").first()
    except Exception:
        pass
    return None


def revoke_server_session(req=None) -> bool:
    """Revokes active server session in database."""
    token = None
    if req:
        token = req.cookies.get(SESSION_COOKIE_NAME)
    if not token:
        try:
            token = request.cookies.get(SESSION_COOKIE_NAME)
        except Exception:
            pass

    if token:
        sess = UserSession.query.filter_by(session_token=token).first()
        if sess:
            sess.is_revoked = True
            db.session.commit()
            return True
    return False


def send_otp_email(to_email: str, otp_code: str, full_name: str = "Colleague"):
    """
    Sends 6-digit OTP verification email via SMTP if configured.
    Falls back to secure console logging in developer/offline environments.
    Returns (sent_via_smtp: bool, status_message: str).
    """
    mail_server = os.environ.get("MAIL_SERVER")
    mail_username = os.environ.get("MAIL_USERNAME")
    mail_password = os.environ.get("MAIL_PASSWORD")
    mail_port = int(os.environ.get("MAIL_PORT", 587))
    mail_sender = os.environ.get("MAIL_DEFAULT_SENDER", f"OxySense Security <no-reply{ALLOWED_DOMAIN}>")
    use_tls = os.environ.get("MAIL_USE_TLS", "True").lower() in ("true", "1", "yes")

    subject = f"OxySense Verification Code: {otp_code}"
    body_text = f"""
Hello {full_name},

Your 6-digit verification code for OxySense IoT Oxygen Cylinder Monitoring is:

    {otp_code}

This code expires in 10 minutes and can only be used once.
If you did not request this verification, please ignore this email.

Institutional Security Team
OxySense @ IILM University
"""

    # If SMTP is configured, attempt delivery
    if mail_server and mail_username and mail_password:
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = mail_sender
            msg["To"] = to_email

            part = MIMEText(body_text, "plain")
            msg.attach(part)

            with smtplib.SMTP(mail_server, mail_port, timeout=8) as server:
                if use_tls:
                    server.starttls()
                server.login(mail_username, mail_password)
                server.sendmail(mail_sender, [to_email], msg.as_string())
            print(f"[OxySense Auth] OTP email successfully dispatched to {to_email}", flush=True)
            return True, "Email successfully sent via SMTP"
        except Exception as smtp_err:
            print(f"[OxySense Auth] SMTP dispatch failed: {smtp_err}. Falling back to console banner.", flush=True)

    # Secure developer console output
    print("=" * 68, flush=True)
    print(f"  [OXYSENSE SECURE OTP DISPATCH] -> {to_email}", flush=True)
    print(f"  VERIFICATION CODE : {otp_code}", flush=True)
    print(f"  EXPIRES IN        : 10 MINUTES (SINGLE-USE)", flush=True)
    print("=" * 68, flush=True)
    return False, "SMTP not configured. Using development console OTP."


def login_required(f):
    """Decorator requiring an active user session."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({
                "success": False,
                "error": "Authentication required. Please sign in with your @iilm.edu account."
            }), 401
        return f(*args, **kwargs)
    return decorated_function


def role_required(allowed_roles: list):
    """Decorator requiring specific role(s) (e.g. ['ADMIN', 'MAIN_ADMIN'])."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user = get_current_user()
            if not user:
                return jsonify({
                    "success": False,
                    "error": "Authentication required."
                }), 401
            if user.role not in allowed_roles and not user.is_main_admin:
                return jsonify({
                    "success": False,
                    "error": f"Access denied. Required role: {', '.join(allowed_roles)}. Your role: {user.role}."
                }), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def main_admin_required(f):
    """Decorator requiring Main Admin privileges exclusively."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({
                "success": False,
                "error": "Authentication required."
            }), 401
        if not user.is_main_admin:
            return jsonify({
                "success": False,
                "error": "Access denied. Only the Main Administrator can modify Admin privileges."
            }), 403
        return f(*args, **kwargs)
    return decorated_function


def verify_esp32_key(req) -> bool:
    """Validates hardware API token from ESP32 headers."""
    expected_key = os.environ.get("ESP32_API_KEY", "oxysense-esp32-secure-token-2026")
    provided_key = req.headers.get("X-ESP32-DEVICE-KEY") or req.headers.get("X-API-KEY")
    if not provided_key and req.headers.get("Authorization"):
        auth_hdr = req.headers.get("Authorization", "")
        if auth_hdr.startswith("Bearer "):
            provided_key = auth_hdr.split("Bearer ", 1)[1].strip()
    return bool(provided_key and secrets.compare_digest(provided_key, expected_key))
