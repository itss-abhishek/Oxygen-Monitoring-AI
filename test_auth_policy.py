"""
test_auth_policy.py — Comprehensive Automated Test Suite for OxySense Authentication Policy
Validates institutional domain restrictions (@iilm.edu), OTP lifecycle, role-based access control,
bootstrap protection, Viewer restrictions, and ESP32 hardware authentication separation.
"""

import pytest
from datetime import datetime, timedelta
from werkzeug.security import check_password_hash
from backend.app import app
from backend.models import db, User, EmailOTP, Alert
from backend.auth import (
    validate_institutional_email,
    generate_secure_otp,
    hash_otp,
    verify_otp_hash,
    ALLOWED_DOMAIN
)
from backend.bootstrap_admin import bootstrap_main_admin


@pytest.fixture
def auth_client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_domain_validator():
    """Requirement 1: Only email addresses ending exactly with @iilm.edu can register."""
    assert validate_institutional_email("student@iilm.edu") is True
    assert validate_institutional_email("dr.sharma@iilm.edu") is True
    assert validate_institutional_email("nurse_priya@iilm.edu") is True

    # Rejections
    assert validate_institutional_email("hacker@gmail.com") is False
    assert validate_institutional_email("user@iilm.edu.com") is False
    assert validate_institutional_email("user@fake-iilm.edu") is False
    assert validate_institutional_email("iilm.edu") is False
    assert validate_institutional_email("") is False
    assert validate_institutional_email(None) is False


def test_registration_request_otp_rejects_invalid_email(auth_client):
    """Registration rejects invalid email format."""
    res = auth_client.post("/api/auth/register-request-otp", json={
        "email": "not-an-email",
        "full_name": "Intruder"
    })
    assert res.status_code == 400
    data = res.get_json()
    assert data["success"] is False


def test_registration_request_otp_success_and_expiry(auth_client):
    """Requirement 3 & 4: Secure 6-digit OTP created with 5-minute expiry."""
    with app.app_context():
        EmailOTP.query.filter_by(email="researcher@iilm.edu").delete()
        db.session.commit()

    res = auth_client.post("/api/auth/register-request-otp", json={
        "email": "researcher@iilm.edu",
        "full_name": "Dr. Researcher"
    })
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True

    with app.app_context():
        otp_rec = EmailOTP.query.filter_by(email="researcher@iilm.edu").order_by(EmailOTP.id.desc()).first()
        assert otp_rec is not None
        assert otp_rec.is_used is False
        diff = (otp_rec.expires_at - otp_rec.created_at).total_seconds()
        assert 290 <= diff <= 310


def test_registration_verify_otp_assigns_viewer_role(auth_client):
    """Requirement 5 & 6: Verification assigns VIEWER role automatically; ignores client role override."""
    from backend.auth import hash_otp_hmac
    with app.app_context():
        EmailOTP.query.filter_by(email="clinical.staff@iilm.edu").delete()
        User.query.filter_by(email="clinical.staff@iilm.edu").delete()
        db.session.commit()

    # Step 1: Request OTP
    auth_client.post("/api/auth/register-request-otp", json={
        "email": "clinical.staff@iilm.edu",
        "full_name": "Staff Member"
    })

    # Retrieve OTP directly for verification test
    with app.app_context():
        raw_otp = "842915"
        otp_rec = EmailOTP.query.filter_by(email="clinical.staff@iilm.edu").order_by(EmailOTP.id.desc()).first()
        otp_rec.otp_hash = hash_otp_hmac(raw_otp, app.secret_key)
        db.session.commit()

    # Step 2: Submit verification with malicious attempt to request ADMIN role
    res = auth_client.post("/api/auth/register-verify-otp", json={
        "email": "clinical.staff@iilm.edu",
        "otp": "842915",
        "password": "SecurePassword123",
        "full_name": "Staff Member",
        "role": "ADMIN"  # Malicious attempt
    })
    assert res.status_code == 201
    user_data = res.get_json()["user"]
    # Policy 5 & 6 enforced: role is strictly VIEWER
    assert user_data["role"] == "VIEWER"
    assert user_data["is_main_admin"] is False
    assert user_data["is_verified"] is True

    with app.app_context():
        # Policy 4 enforced: OTP marked as used (cannot be reused)
        used_otp = EmailOTP.query.filter_by(email="clinical.staff@iilm.edu").order_by(EmailOTP.id.desc()).first()
        assert used_otp.is_used is True

    # Attempting to reuse the OTP must fail
    res_reuse = auth_client.post("/api/auth/register-verify-otp", json={
        "email": "clinical.staff@iilm.edu",
        "otp": "842915",
        "password": "AnotherPassword123"
    })
    assert res_reuse.status_code == 400


def test_main_admin_bootstrap_one_time(auth_client):
    """Requirement 7: First admin created through secure bootstrap; subsequent bootstrap blocked."""
    with app.app_context():
        User.query.delete()
        db.session.commit()

        success_first = bootstrap_main_admin("head.biomed@iilm.edu", "Head Admin", "AdminPass@2026")
        assert success_first is True

        admin_user = User.query.filter_by(email="head.biomed@iilm.edu").first()
        assert admin_user.is_main_admin is True
        assert admin_user.role == "MAIN_ADMIN"

        # Second bootstrap attempt must abort
        success_second = bootstrap_main_admin("second.admin@iilm.edu", "Second Admin", "SecondPass@2026")
        assert success_second is False

        # Restore admin@iilm.edu for other tests
        User.query.delete()
        bootstrap_main_admin("admin@iilm.edu", "Main Administrator", "Admin@IILM2026")
        db.session.commit()


def test_role_promotion_permissions(auth_client):
    """Requirement 8 & 9: Only Main Admin can promote to Admin. Other Admins cannot change Admin roles."""
    with app.app_context():
        # Setup Main Admin
        main_adm = User.query.filter_by(is_main_admin=True).first()
        if not main_adm:
            bootstrap_main_admin("admin@iilm.edu", "Main Administrator", "Admin@IILM2026")
            main_adm = User.query.filter_by(is_main_admin=True).first()
        main_adm_id = main_adm.id

        # Setup standard Admin
        sub_adm = User.query.filter_by(email="sub.admin@iilm.edu").first()
        if not sub_adm:
            sub_adm = User(
                email="sub.admin@iilm.edu",
                full_name="Sub Admin",
                password_hash="dummy",
                role="ADMIN",
                is_main_admin=False,
                is_verified=True,
                status="ACTIVE"
            )
            db.session.add(sub_adm)

        # Setup standard Viewer
        viewer = User.query.filter_by(email="regular.viewer@iilm.edu").first()
        if not viewer:
            viewer = User(
                email="regular.viewer@iilm.edu",
                full_name="Regular Viewer",
                password_hash="dummy",
                role="VIEWER",
                is_main_admin=False,
                is_verified=True,
                status="ACTIVE"
            )
            db.session.add(viewer)
        else:
            viewer.role = "VIEWER"

        db.session.commit()
        viewer_id = viewer.id
        sub_adm_id = sub_adm.id

    # 1. Standard Admin attempts to promote Viewer -> Must get 403 Forbidden!
    with auth_client.session_transaction() as sess:
        sess["user_id"] = sub_adm_id
        sess["user"] = {"id": sub_adm_id, "role": "ADMIN", "is_main_admin": False}

    res_sub = auth_client.post(f"/api/admin/users/{viewer_id}/role", json={"role": "ADMIN"})
    assert res_sub.status_code == 403
    assert "Only the Main Administrator" in res_sub.get_json()["error"]

    # 2. Main Admin promotes Viewer -> Allowed (200 OK)
    with auth_client.session_transaction() as sess:
        sess["user_id"] = main_adm_id
        sess["user"] = {"id": main_adm_id, "role": "MAIN_ADMIN", "is_main_admin": True}

    res_main = auth_client.post(f"/api/admin/users/{viewer_id}/role", json={"role": "ADMIN"})
    assert res_main.status_code == 200
    assert res_main.get_json()["user"]["role"] == "ADMIN"


def test_viewer_permission_enforcement_on_backend(auth_client):
    """Requirement 10 & 11: Viewers can read telemetry, but cannot modify data or acknowledge alerts."""
    with app.app_context():
        viewer = User(
            email="nurse.viewer@iilm.edu",
            full_name="Nurse Viewer",
            password_hash="dummy",
            role="VIEWER",
            is_main_admin=False,
            is_verified=True,
            status="ACTIVE"
        )
        db.session.add(viewer)
        # Seed an alert
        test_alert = Alert(cylinder_id="CYL-ICU-101", alert_type="WARNING", message="Test Warning")
        db.session.add(test_alert)
        db.session.commit()
        v_id = viewer.id
        alert_id = test_alert.id

    # Authenticate as Viewer
    with auth_client.session_transaction() as sess:
        sess["user_id"] = v_id
        sess["user"] = {"id": v_id, "role": "VIEWER", "is_main_admin": False}

    # 1. Viewer CAN read overview & alerts
    res_overview = auth_client.get("/api/overview")
    assert res_overview.status_code == 200
    res_alerts = auth_client.get("/api/alerts")
    assert res_alerts.status_code == 200

    # 2. Viewer CANNOT acknowledge alerts (Backend 403)
    res_ack = auth_client.post("/api/alerts/acknowledge", json={"alert_id": f"ALT-{alert_id}"})
    assert res_ack.status_code == 403
    assert "Viewers cannot acknowledge alerts" in res_ack.get_json()["error"]

    # 3. Viewer CANNOT trigger simulation scenarios (Backend 403)
    res_sim = auth_client.post("/api/simulation/scenario", json={"scenario": "LOW_PRESSURE"})
    assert res_sim.status_code == 403
    assert "Viewers cannot trigger simulation" in res_sim.get_json()["error"]

    # 4. Viewer CANNOT modify settings (Backend 403)
    res_set = auth_client.post("/api/settings", json={"warning_threshold_bar": 45.0})
    assert res_set.status_code == 403
    assert "Viewers cannot modify system settings" in res_set.get_json()["error"]

    # 5. Viewer CANNOT access User Management (Backend 403)
    res_users = auth_client.get("/api/admin/users")
    assert res_users.status_code == 403


def test_esp32_hardware_key_separate_authentication(auth_client):
    """Requirement 14: Keep ESP32 device authentication separate from browser login."""
    payload = {
        "cylinders": [{"cylinder_id": "CYL-ICU-101", "pressure_bar": 150.0, "flow_lpm": 2.0}]
    }

    # Turn off test bypass to verify hardware key requirement
    app.config["TESTING"] = False
    try:
        # 1. Ingestion without key -> 401 Unauthorized
        res_no_key = auth_client.post("/api/telemetry/hardware-ingest", json=payload)
        assert res_no_key.status_code == 401

        # 2. Ingestion with wrong key -> 401 Unauthorized
        res_wrong_key = auth_client.post(
            "/api/telemetry/hardware-ingest",
            json=payload,
            headers={"X-ESP32-DEVICE-KEY": "wrong-key"}
        )
        assert res_wrong_key.status_code == 401

        # 3. Ingestion with correct key -> 200 OK
        res_correct = auth_client.post(
            "/api/telemetry/hardware-ingest",
            json=payload,
            headers={"X-ESP32-DEVICE-KEY": "oxysense-esp32-secure-token-2026"}
        )
        assert res_correct.status_code == 200
        assert res_correct.get_json()["success"] is True
    finally:
        app.config["TESTING"] = True


def test_login_with_email_otp(auth_client):
    """Verify passwordless login via Email OTP."""
    # 1. Non-existent account -> 404
    res_unknown = auth_client.post(
        "/api/auth/login-request-otp",
        json={"email": "nobody@iilm.edu"}
    )
    assert res_unknown.status_code == 404

    # 2. Existing verified admin -> request OTP
    res_req = auth_client.post(
        "/api/auth/login-request-otp",
        json={"email": "admin@iilm.edu"}
    )
    assert res_req.status_code == 200
    data = res_req.get_json()
    assert data["success"] is True

    # Ensure no leaked dev_otp in API response
    assert "dev_otp" not in data

    # Retrieve dispatched OTP from DB and set known test hash
    raw_otp = "654321"
    with app.app_context():
        otp_rec = EmailOTP.query.filter_by(
            email="admin@iilm.edu",
            purpose="LOGIN",
            is_used=False
        ).order_by(EmailOTP.id.desc()).first()
        assert otp_rec is not None
        otp_rec.otp_hash = hash_otp(raw_otp, app.secret_key)
        db.session.commit()

    res_verify = auth_client.post(
        "/api/auth/login-verify-otp",
        json={"email": "admin@iilm.edu", "otp": raw_otp}
    )
    assert res_verify.status_code == 200
    assert res_verify.get_json()["success"] is True
    assert res_verify.get_json()["user"]["role"] == "MAIN_ADMIN"


def test_unified_send_and_verify_otp_new_and_existing_user(auth_client, monkeypatch):
    """Test unified /api/auth/send-otp and /api/auth/verify-otp with Resend mocked."""
    from backend.auth import hash_otp_hmac

    # Mock send_resend_otp_email so no external HTTP request is made
    import backend.app as app_module
    monkeypatch.setattr(app_module, "send_resend_otp_email", lambda email, otp, **kwargs: (True, "sent"))

    target_email = "newpatient@iilm.edu"
    with app.app_context():
        EmailOTP.query.filter_by(email=target_email).delete()
        User.query.filter_by(email=target_email).delete()
        db.session.commit()

    # 1. Invalid email check (rejects non-institutional)
    res_bad = auth_client.post("/api/auth/send-otp", json={"email": "bad@external.com"})
    assert res_bad.status_code == 400

    # 2. Dispatch OTP for authorized institutional email
    res_send = auth_client.post("/api/auth/send-otp", json={"email": target_email})
    assert res_send.status_code == 200
    assert res_send.get_json()["success"] is True

    # 3. 60-second cooldown enforcement
    res_cooldown = auth_client.post("/api/auth/send-otp", json={"email": target_email})
    assert res_cooldown.status_code == 429
    assert "wait" in res_cooldown.get_json()["error"].lower()

    # Retrieve and force known OTP hash
    raw_code = "789123"
    with app.app_context():
        otp_rec = EmailOTP.query.filter_by(email=target_email, is_used=False).order_by(EmailOTP.id.desc()).first()
        assert otp_rec is not None
        otp_rec.otp_hash = hash_otp_hmac(raw_code, app.secret_key)
        db.session.commit()

    # 4. Wrong OTP check
    res_wrong = auth_client.post("/api/auth/verify-otp", json={"email": target_email, "otp": "000000"})
    assert res_wrong.status_code == 400

    # 5. Correct OTP -> auto-registers new user as VIEWER & logs in
    res_ok = auth_client.post("/api/auth/verify-otp", json={"email": target_email, "otp": raw_code})
    assert res_ok.status_code == 200
    user_data = res_ok.get_json()["user"]
    assert user_data["email"] == target_email
    assert user_data["role"] == "VIEWER"

    # 6. Replay attack / single-use: cannot reuse OTP
    res_reuse = auth_client.post("/api/auth/verify-otp", json={"email": target_email, "otp": raw_code})
    assert res_reuse.status_code == 400


def test_passwordless_account_rejects_password_login(auth_client, monkeypatch):
    """Ensure passwordless users cannot authenticate through POST /api/auth/login."""
    from backend.auth import hash_otp_hmac
    import backend.app as app_module
    monkeypatch.setattr(app_module, "send_resend_otp_email", lambda email, otp, **kwargs: (True, "sent"))

    email = "nopassword@iilm.edu"
    with app.app_context():
        EmailOTP.query.filter_by(email=email).delete()
        User.query.filter_by(email=email).delete()
        db.session.commit()

    auth_client.post("/api/auth/send-otp", json={"email": email})
    with app.app_context():
        otp_rec = EmailOTP.query.filter_by(email=email, is_used=False).order_by(EmailOTP.id.desc()).first()
        otp_rec.otp_hash = hash_otp_hmac("112233", app.secret_key)
        db.session.commit()

    # Verify and create user
    auth_client.post("/api/auth/verify-otp", json={"email": email, "otp": "112233"})

    # Try password login with blank, random or empty passwords -> all rejected
    for pw in ["", "password123", "!disabled:passwordless:test"]:
        res_pw = auth_client.post("/api/auth/login", json={"email": email, "password": pw})
        assert res_pw.status_code in (400, 401)


def test_server_session_me_and_logout(auth_client, monkeypatch):
    """Test server-backed session cookie validation via /api/auth/me and logout revocation."""
    from backend.auth import hash_otp_hmac
    import backend.app as app_module
    monkeypatch.setattr(app_module, "send_resend_otp_email", lambda email, otp, **kwargs: (True, "sent"))

    email = "session_user@iilm.edu"
    with app.app_context():
        EmailOTP.query.filter_by(email=email).delete()
        User.query.filter_by(email=email).delete()
        db.session.commit()

    auth_client.post("/api/auth/send-otp", json={"email": email})
    with app.app_context():
        otp_rec = EmailOTP.query.filter_by(email=email, is_used=False).order_by(EmailOTP.id.desc()).first()
        otp_rec.otp_hash = hash_otp_hmac("554433", app.secret_key)
        db.session.commit()

    # Login to acquire session cookie
    auth_client.post("/api/auth/verify-otp", json={"email": email, "otp": "554433"})

    # GET /api/auth/me should return user
    res_me = auth_client.get("/api/auth/me")
    assert res_me.status_code == 200
    assert res_me.get_json()["user"]["email"] == email

    # POST /api/auth/logout should revoke session
    res_logout = auth_client.post("/api/auth/logout")
    assert res_logout.status_code == 200

    # GET /api/auth/me should now return 401
    res_me_after = auth_client.get("/api/auth/me")
    assert res_me_after.status_code == 401


def test_direct_email_password_registration_and_login(auth_client):
    """Test institutional email and password registration and login without OTP."""
    email = "rootsathi_user@iilm.edu"
    with app.app_context():
        User.query.filter_by(email=email).delete()
        db.session.commit()

    # 1. Non-institutional email rejected
    res_external = auth_client.post("/api/auth/register", json={
        "full_name": "External User",
        "email": "external@gmail.com",
        "password": "Password123"
    })
    assert res_external.status_code == 400
    assert "@iilm.edu" in res_external.get_json()["error"]

    # 2. Too short password
    res_short_pw = auth_client.post("/api/auth/register", json={
        "full_name": "Test User",
        "email": email,
        "password": "123"
    })
    assert res_short_pw.status_code == 400

    # 3. Successful direct registration
    res_reg = auth_client.post("/api/auth/register", json={
        "full_name": "Dr. Rootsathi",
        "email": email,
        "password": "SecurePassword123"
    })
    assert res_reg.status_code == 201
    assert res_reg.get_json()["success"] is True
    assert res_reg.get_json()["user"]["email"] == email
    assert res_reg.get_json()["user"]["role"] == "VIEWER"

    # 4. Duplicate registration rejected
    res_dup = auth_client.post("/api/auth/register", json={
        "full_name": "Dr. Rootsathi",
        "email": email,
        "password": "SecurePassword123"
    })
    assert res_dup.status_code == 409

    # 5. Direct login with correct credentials
    res_login = auth_client.post("/api/auth/login", json={
        "email": email,
        "password": "SecurePassword123"
    })
    assert res_login.status_code == 200
    assert res_login.get_json()["success"] is True
    assert res_login.get_json()["user"]["email"] == email

    # 6. Direct login with wrong password rejected
    res_wrong = auth_client.post("/api/auth/login", json={
        "email": email,
        "password": "WrongPassword"
    })
    assert res_wrong.status_code == 401



