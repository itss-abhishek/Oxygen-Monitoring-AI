"""
backend/app.py — Flask REST API Server for OxySense Web Dashboard.
"""

import os
import io
import csv
import json
import time
import secrets
import threading
from datetime import datetime, timedelta, timezone
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from flask import Flask, jsonify, request, render_template, Response, session, has_app_context
import hmac
from backend.simulation_engine import telemetry_instance, generate_ai_insights
from backend.mock_data import MOCK_CYLINDERS
from backend.models import db, Cylinder, Telemetry, Alert
from backend.database import init_db, prune_telemetry_older_than

def verify_esp32_key(req) -> bool:
    """Verifies X-ESP32-KEY header for hardware telemetry ingestion."""
    expected_key = os.environ.get("ESP32_SECRET_KEY", "OxySense-Hardware-SecKey-2026")
    provided_key = req.headers.get("X-ESP32-KEY")
    return bool(provided_key and hmac.compare_digest(provided_key, expected_key))

try:
    import serial
    import serial.tools.list_ports
except ImportError:
    serial = None

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
template_dir = os.path.join(BASE_DIR, "templates")
if not os.path.isdir(template_dir):
    template_dir = os.path.abspath("templates")

static_dir = os.path.join(BASE_DIR, "static")
if not os.path.isdir(static_dir):
    static_dir = os.path.abspath("static")

app = Flask(
    __name__,
    template_folder=template_dir,
    static_folder=static_dir
)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.secret_key = os.environ.get("SESSION_SECRET") or os.environ.get("FLASK_SECRET_KEY", "oxysense-demo-secret-key-2026")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("FLASK_ENV") == "production" or bool(os.environ.get("VERCEL"))

# Initialize SQLite database (oxygen_monitoring.db) and demonstration fleet models
init_db(app)


# ---------------------------------------------------------------------------
# Page Route
# ---------------------------------------------------------------------------

@app.errorhandler(Exception)
def handle_exception(e):
    import traceback
    traceback.print_exc()
    code = getattr(e, "code", 500)
    return jsonify({"success": False, "error": str(e), "requested_path": request.path}), code

@app.route("/")
@app.route("/api")
@app.route("/api/index")
@app.route("/api/index.py")
def index():
    return render_template("index.html")

# ---------------------------------------------------------------------------
# API Endpoints
# ---------------------------------------------------------------------------

def _sync_cloud_hardware_state():
    """On Vercel serverless, sync hardware connect/disconnect state via Supabase Telemetry."""
    if not os.environ.get("VERCEL") or telemetry_instance.config.get("simulation_mode"):
        return

    def _run_sync():
        cid = telemetry_instance.config["cylinder_id"]
        latest_hw = (
            Telemetry.query
            .filter(Telemetry.cylinder_id.ilike(cid), Telemetry.data_source == "HARDWARE_ESP32")
            .order_by(Telemetry.timestamp.desc())
            .first()
        )
        now_utc = datetime.utcnow()
        if latest_hw and latest_hw.timestamp and (now_utc - latest_hw.timestamp).total_seconds() <= 30.0:
            telemetry_instance.current_pressure_bar = float(latest_hw.pressure_bar)
            telemetry_instance.current_flow_lpm = float(latest_hw.flow_rate_lpm)
            telemetry_instance.is_sensor_connected = True
            telemetry_instance.hardware_active = True
            telemetry_instance.last_hardware_time = datetime.now()
            telemetry_instance.last_update = datetime.now()
            telemetry_instance.last_update_utc = latest_hw.timestamp.replace(tzinfo=timezone.utc)

            # Hydrate cold-Lambda history from DB so charts stay continuous across serverless instances
            if not telemetry_instance.history:
                recent_pts = (
                    Telemetry.query
                    .filter(Telemetry.cylinder_id.ilike(cid))
                    .order_by(Telemetry.timestamp.desc())
                    .limit(25)
                    .all()
                )
                cap_l = telemetry_instance.config.get("cylinder_capacity_litres", 660.0)
                max_p = telemetry_instance.config.get("max_pressure_bar", 200.0)
                for r in reversed(recent_pts):
                    p_b = round(float(r.pressure_bar), 1)
                    f_l = round(float(r.flow_rate_lpm), 2)
                    ete_m = round((cap_l * (p_b / max_p)) / f_l, 1) if (p_b > 0 and f_l > 0 and max_p > 0) else 0
                    telemetry_instance.history.append({
                        "timestamp": r.timestamp.strftime("%H:%M:%S") if r.timestamp else "",
                        "iso_time": r.timestamp.replace(tzinfo=timezone.utc).isoformat() if r.timestamp else "",
                        "pressure_bar": p_b,
                        "pressure_psi": round(p_b * 14.5038, 0),
                        "flow_lpm": f_l,
                        "remaining_pct": round((p_b / max_p) * 100, 1) if max_p > 0 else 0,
                        "ete_minutes": ete_m,
                        "status": classify_cylinder_status(p_b, True)
                    })
        else:
            telemetry_instance.is_sensor_connected = False
            telemetry_instance.hardware_active = False
            telemetry_instance.current_pressure_bar = 0.0
            telemetry_instance.current_flow_lpm = 0.0

    try:
        _run_sync()
    except Exception:
        try:
            db.session.rollback()
            _run_sync()
        except Exception:
            try:
                db.session.rollback()
            except Exception:
                pass

@app.route("/api/overview", methods=["GET"])
def get_overview():
    """Unified telemetry overview for top metric cards and status banner."""
    _sync_cloud_hardware_state()
    payload = telemetry_instance.get_overview_payload()
    payload["hardware_bridge"] = hardware_bridge_state
    return jsonify(payload)

@app.route("/api/live-stream", methods=["GET"])
def get_live_stream():
    """Tick forward simulation and return updated readings and recent history."""
    _sync_cloud_hardware_state()
    telemetry_instance.tick_simulation()
    payload = telemetry_instance.get_overview_payload()
    payload["history"] = telemetry_instance.history
    payload["hardware_bridge"] = hardware_bridge_state
    return jsonify(payload)

@app.route("/api/history", methods=["GET"])
def get_history():
    """Returns telemetry time-series backed by SQLite database with in-memory fallback."""
    range_param = request.args.get("range", "15m")
    cyl_id = request.args.get("cylinder_id", telemetry_instance.config["cylinder_id"])

    limit_map = {"15m": 30, "1h": 60, "24h": 300}
    limit = limit_map.get(range_param, 60)

    try:
        db_cyl = Cylinder.query.filter(Cylinder.cylinder_id.ilike(cyl_id)).first()
        if db_cyl:
            records = Telemetry.query.filter_by(cylinder_db_id=db_cyl.id).order_by(Telemetry.timestamp.desc()).limit(limit).all()
            if records:
                pts = []
                for r in reversed(records):
                    p_bar = round(float(r.pressure_bar), 1)
                    f_lpm = round(float(r.flow_rate_lpm), 2)
                    ts_str = r.timestamp.strftime("%H:%M:%S") if r.timestamp else ""
                    iso_str = r.timestamp.replace(tzinfo=timezone.utc).isoformat() if r.timestamp else ""
                    rem_pct = round((p_bar / 200.0) * 100, 1)
                    ete_m = round((db_cyl.capacity_l or 660.0) * (p_bar / 200.0) / max(0.1, f_lpm), 1) if p_bar > 0 and f_lpm > 0 else 0
                    stat = "NORMAL"
                    if p_bar <= 20.0:
                        stat = "CRITICAL"
                    elif p_bar <= 50.0:
                        stat = "LOW_PRESSURE"
                    pts.append({
                        "timestamp": ts_str,
                        "iso_time": iso_str,
                        "pressure_bar": p_bar,
                        "pressure_psi": round(p_bar * 14.5038, 0),
                        "flow_lpm": f_lpm,
                        "remaining_pct": rem_pct,
                        "ete_minutes": ete_m,
                        "status": stat,
                        "data_source": r.data_source,
                        "is_simulated": r.is_simulated
                    })
                return jsonify({"range": range_param, "points": pts, "total": len(pts)})
    except Exception:
        pass

    # Return in-memory historical points as fallback
    pts = telemetry_instance.history
    if range_param == "15m":
        pts = pts[-15:]
    elif range_param == "1h":
        pts = pts[-30:]
    return jsonify({
        "range": range_param,
        "points": pts,
        "total": len(pts)
    })

@app.route("/api/cylinders", methods=["GET"])
def list_cylinders():
    """Searchable & filterable hospital cylinder fleet backed by SQLite database."""
    search = request.args.get("search", "").lower().strip()
    status_filter = request.args.get("status", "ALL").upper().strip()

    # Mirror live primary cylinder into the fleet list
    primary_live = telemetry_instance.get_overview_payload()
    
    # Query SQLite database first, fallback to mock if DB empty
    try:
        db_cylinders = Cylinder.query.all()
        source_fleet = [c.to_dict() for c in db_cylinders] if db_cylinders else MOCK_CYLINDERS
    except Exception:
        source_fleet = MOCK_CYLINDERS

    updated_fleet = []
    for c in source_fleet:
        item = dict(c)
        if item["id"] == telemetry_instance.config["cylinder_id"]:
            item["pressure_bar"] = primary_live["pressure"]["bar"]
            item["pressure_psi"] = primary_live["pressure"]["psi"]
            item["flow_lpm"] = primary_live["flow"]["value"]
            item["status"] = primary_live["status"]["level"]
            item["ete"] = primary_live["ete"]["display"]
            item["last_updated"] = primary_live["device"]["last_update"]
        updated_fleet.append(item)

    results = []
    for c in updated_fleet:
        if status_filter != "ALL" and c["status"] != status_filter:
            continue
        if search and (search not in c["id"].lower() and search not in c["ward"].lower() and search not in c["patient"].lower()):
            continue
        results.append(c)

    return jsonify({"cylinders": results, "total": len(results)})

@app.route("/api/cylinders/active", methods=["GET", "POST"])
def active_cylinder():
    """Get or switch the active monitored cylinder on the overview dashboard."""
    if request.method == "POST":
        data = request.get_json() or {}
        cyl_id = (data.get("cylinder_id") or "").strip().upper()

        # Check database first
        db_cyl = Cylinder.query.filter(Cylinder.cylinder_id.ilike(cyl_id)).first()
        if db_cyl:
            c_dict = db_cyl.to_dict()
            telemetry_instance.switch_active_cylinder(c_dict)
            return jsonify({
                "success": True,
                "active_cylinder_id": db_cyl.cylinder_id,
                "cylinder": c_dict,
                "overview": telemetry_instance.get_overview_payload()
            })

        for c in MOCK_CYLINDERS:
            if c["id"].upper() == cyl_id:
                telemetry_instance.switch_active_cylinder(c)
                return jsonify({
                    "success": True,
                    "active_cylinder_id": c["id"],
                    "cylinder": c,
                    "overview": telemetry_instance.get_overview_payload()
                })
        return jsonify({"success": False, "error": f"Cylinder {cyl_id} not found"}), 404

    return jsonify({
        "success": True,
        "active_cylinder_id": telemetry_instance.config["cylinder_id"],
        "overview": telemetry_instance.get_overview_payload()
    })

@app.route("/api/cylinders/<cyl_id>", methods=["GET"])
def get_cylinder_detail(cyl_id):
    """Detailed view for cylinder modal backed by SQLite."""
    cyl_id_clean = (cyl_id or "").strip().upper()
    db_c = Cylinder.query.filter(Cylinder.cylinder_id.ilike(cyl_id_clean)).first()
    if db_c:
        item = db_c.to_dict()
        if item["id"] == telemetry_instance.config["cylinder_id"]:
            live = telemetry_instance.get_overview_payload()
            item["pressure_bar"] = live["pressure"]["bar"]
            item["pressure_psi"] = live["pressure"]["psi"]
            item["flow_lpm"] = live["flow"]["value"]
            item["status"] = live["status"]["level"]
            item["ete"] = live["ete"]["display"]
        return jsonify({"success": True, "cylinder": item})

    for c in MOCK_CYLINDERS:
        if c["id"].upper() == cyl_id_clean:
            item = dict(c)
            if item["id"] == telemetry_instance.config["cylinder_id"]:
                live = telemetry_instance.get_overview_payload()
                item["pressure_bar"] = live["pressure"]["bar"]
                item["pressure_psi"] = live["pressure"]["psi"]
                item["flow_lpm"] = live["flow"]["value"]
                item["status"] = live["status"]["level"]
                item["ete"] = live["ete"]["display"]
            return jsonify({"success": True, "cylinder": item})
    return jsonify({"success": False, "error": "Cylinder not found"}), 404

@app.route("/api/cylinders/<cyl_id>/telemetry", methods=["GET"])
def get_cylinder_telemetry_history(cyl_id):
    """Retrieve historical telemetry readings from SQLite database for a cylinder."""
    cyl_id_clean = (cyl_id or "").strip().upper()
    db_cyl = Cylinder.query.filter(Cylinder.cylinder_id.ilike(cyl_id_clean)).first()
    if not db_cyl:
        return jsonify({"success": False, "error": f"Cylinder '{cyl_id}' not found"}), 404

    limit = request.args.get("limit", 100, type=int)
    if limit < 1 or limit > 5000:
        limit = 500

    total_in_db = Telemetry.query.filter_by(cylinder_db_id=db_cyl.id).count()
    records = Telemetry.query.filter_by(cylinder_db_id=db_cyl.id).order_by(Telemetry.timestamp.desc()).limit(limit).all()
    history = [r.to_dict() for r in reversed(records)]
    return jsonify({
        "success": True,
        "cylinder_id": db_cyl.cylinder_id,
        "total_records": total_in_db,
        "returned_records": len(history),
        "telemetry": history
    })

@app.route("/api/alerts", methods=["GET"])
def get_alerts():
    """Active and logged alerts backed by SQLite database."""
    try:
        db_alerts = Alert.query.order_by(Alert.created_at.desc()).all()
        alert_list = [a.to_dict() for a in db_alerts] if db_alerts else telemetry_instance.alerts
    except Exception:
        alert_list = telemetry_instance.alerts

    active_cnt = len([a for a in alert_list if not a.get("acknowledged", a.get("is_resolved", False))])
    return jsonify({
        "alerts": alert_list,
        "active_count": active_cnt
    })

@app.route("/api/alerts/acknowledge", methods=["POST"])
def acknowledge_alert():
    """Acknowledge an alert."""
    data = request.get_json() or {}
    alert_id = str(data.get("alert_id", "")).strip()

    # Update database alert if ID matches
    try:
        raw_num = int(alert_id.replace("ALT-", ""))
        db_alert = Alert.query.get(raw_num)
        if db_alert:
            db_alert.is_resolved = True
            db.session.commit()
    except Exception:
        db.session.rollback()

    for a in telemetry_instance.alerts:
        if a["id"] == alert_id:
            a["acknowledged"] = True
            return jsonify({"success": True, "alert_id": alert_id})
    return jsonify({"success": True, "alert_id": alert_id})

NOMINAL_REFILL_PRESSURES = {
    "CYL-ICU-101": 160.0,
    "CYL-ER-204": 180.0,
    "CYL-GW-302": 190.0,
    "CYL-REC-108": 165.0,
    "CYL-PED-044": 145.0,
    "CYL-TRANS-012": 105.0
}

@app.route("/api/simulation/scenario", methods=["POST"])
def set_scenario():
    """Set simulation scenario: NORMAL, LOW_PRESSURE, SENSOR_DISCONNECTED, RESET"""
    data = request.get_json(silent=True) or {}
    scenario = data.get("scenario", "RESET").upper()
    now = datetime.now()
    is_hw = bool(
        telemetry_instance.hardware_active
        and telemetry_instance.last_hardware_time
        and (now - telemetry_instance.last_hardware_time).total_seconds() <= 3.5
    )

    if scenario == "RESET":
        # Oxygen Refilling: refill active cylinder and entire hospital fleet back to full capacity
        for c in MOCK_CYLINDERS:
            refill_p = NOMINAL_REFILL_PRESSURES.get(c["id"], 160.0)
            c["pressure_bar"] = refill_p
            c["pressure_psi"] = round(refill_p * 14.5038, 0)
            c["flow_lpm"] = 2.0
            c["status"] = "NORMAL"
            c["ete"] = calculate_cylinder_ete(c.get("capacity_l", 660), refill_p, 2.0)
            c["last_updated"] = f"Refilled ({now.strftime('%H:%M:%S')})"

        # Sync refill to SQLite database
        try:
            for cyl_id_k, refill_val in NOMINAL_REFILL_PRESSURES.items():
                db_c = Cylinder.query.filter_by(cylinder_id=cyl_id_k).first()
                if db_c:
                    db_c.pressure_bar = refill_val
                    db_c.flow_rate_lpm = 2.0
                    db_c.status = "NORMAL"
                    db_c.last_updated = datetime.utcnow()
            db.session.commit()
        except Exception:
            db.session.rollback()

        cur_id = telemetry_instance.config["cylinder_id"]
        refill_p = NOMINAL_REFILL_PRESSURES.get(cur_id, 160.0)
        telemetry_instance.current_pressure_bar = refill_p
        telemetry_instance.current_flow_lpm = telemetry_instance.config.get("prescribed_flow_lpm", 2.0)
        telemetry_instance.simulation_scenario = "NORMAL"

        if not is_hw:
            # Without physical ESP32, keep simulation OFF and dashboard offline
            telemetry_instance.simulation_scenario = "NORMAL"
            telemetry_instance.config["simulation_mode"] = False
            telemetry_instance.is_sensor_connected = False
            telemetry_instance.hardware_active = False
            telemetry_instance.current_pressure_bar = 0.0
            telemetry_instance.current_flow_lpm = 0.0
            for a in telemetry_instance.alerts:
                a["acknowledged"] = True
            return jsonify({
                "success": True,
                "scenario": "NORMAL",
                "message": "Reset complete. No ESP32 connected — dashboard remains offline.",
                "state": telemetry_instance.get_overview_payload()
            })

        telemetry_instance.is_sensor_connected = True
        telemetry_instance.hardware_active = True
        telemetry_instance.simulation_scenario = "NORMAL"
        for a in telemetry_instance.alerts:
            a["acknowledged"] = True
        telemetry_instance.alerts.insert(0, {
            "id": f"ALT-REFILL-{int(time.time())}",
            "severity": "INFO",
            "title": "Oxygen Cylinder Refilled",
            "description": f"Cylinder {cur_id} refilled to {refill_p:.0f} bar ({refill_p * 14.5038:.0f} PSI). Telemetry nominal.",
            "timestamp": now.strftime("%H:%M:%S"),
            "acknowledged": True
        })

        telemetry_instance.switch_active_cylinder({
            "id": cur_id,
            "ward": telemetry_instance.config["ward"],
            "capacity_l": telemetry_instance.config["cylinder_capacity_litres"],
            "pressure_bar": refill_p,
            "flow_lpm": telemetry_instance.current_flow_lpm
        })

        return jsonify({
            "success": True,
            "scenario": "NORMAL",
            "message": f"Oxygen Refilled: Cylinder {cur_id} restored to {refill_p:.0f} bar ({refill_p * 14.5038:.0f} PSI).",
            "state": telemetry_instance.get_overview_payload()
        })

    telemetry_instance.set_scenario(scenario)
    return jsonify({
        "success": True,
        "scenario": telemetry_instance.simulation_scenario,
        "state": telemetry_instance.get_overview_payload()
    })

@app.route("/api/ai-insights", methods=["GET"])
def get_ai_insights():
    """Clinical AI operational recommendations for oxygen cylinder inventory (Groq + rule fallback)."""
    try:
        target_cyl_id = request.args.get("cylinder_id")
        if target_cyl_id:
            target_clean = target_cyl_id.strip().upper()
            if target_clean != (telemetry_instance.config.get("cylinder_id") or "").upper():
                db_target = Cylinder.query.filter(Cylinder.cylinder_id.ilike(target_clean)).first()
                if db_target:
                    telemetry_instance.switch_active_cylinder(db_target.to_dict())
                else:
                    for c in MOCK_CYLINDERS:
                        if c["id"].upper() == target_clean:
                            telemetry_instance.switch_active_cylinder(c)
                            break

        inventory_summary = {
            "total_cylinders": 0,
            "normal_count": 0,
            "warning_count": 0,
            "critical_count": 0,
            "critical_cylinders": [],
            "warning_cylinders": []
        }
        active_alerts = []

        try:
            db_cyls = Cylinder.query.all()
            if db_cyls:
                inventory_summary["total_cylinders"] = len(db_cyls)
                for c in db_cyls:
                    st = (c.status or "NORMAL").upper()
                    p_val = float(c.pressure_bar) if c.pressure_bar is not None else 0.0
                    if st == "CRITICAL" or p_val <= 20.0:
                        inventory_summary["critical_count"] += 1
                        inventory_summary["critical_cylinders"].append(f"{c.cylinder_id} ({c.ward or 'Ward'} - {p_val:.1f} bar)")
                    elif st in ("LOW_PRESSURE", "WARNING") or p_val <= 50.0:
                        inventory_summary["warning_count"] += 1
                        inventory_summary["warning_cylinders"].append(f"{c.cylinder_id} ({c.ward or 'Ward'} - {p_val:.1f} bar)")
                    else:
                        inventory_summary["normal_count"] += 1

            unresolved = Alert.query.filter_by(is_resolved=False).order_by(Alert.created_at.desc()).limit(5).all()
            active_alerts = [a.to_dict() for a in unresolved]
        except Exception:
            pass

        insights = generate_ai_insights(
            state=telemetry_instance,
            inventory_summary=inventory_summary,
            active_alerts=active_alerts
        )
        return jsonify(insights)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e), "traceback": traceback.format_exc()}), 500

@app.route("/api/settings", methods=["GET", "POST"])
def manage_settings():
    """Get or update system settings."""
    if request.method == "POST":
        data = request.get_json() or {}
        if "warning_threshold_bar" in data:
            telemetry_instance.config["warning_threshold_bar"] = float(data["warning_threshold_bar"])
        if "critical_threshold_bar" in data:
            telemetry_instance.config["critical_threshold_bar"] = float(data["critical_threshold_bar"])
        if "prescribed_flow_lpm" in data:
            telemetry_instance.config["prescribed_flow_lpm"] = float(data["prescribed_flow_lpm"])
        if "cylinder_capacity_litres" in data:
            telemetry_instance.config["cylinder_capacity_litres"] = float(data["cylinder_capacity_litres"])
        if "pressure_unit" in data:
            telemetry_instance.config["pressure_unit"] = data["pressure_unit"].upper()
        return jsonify({"success": True, "config": telemetry_instance.config})
    return jsonify({"config": telemetry_instance.config})

@app.route("/api/export-csv", methods=["GET"])
def export_csv():
    """Export time-series telemetry to CSV for auditing backed by SQLite database."""
    cyl_id = request.args.get("cylinder_id", telemetry_instance.config["cylinder_id"])
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Cylinder ID", "ISO Timestamp", "Clock Time", "Pressure (Bar)", "Pressure (PSI)", "Flow (L/min)", "Remaining %", "Status", "Note"])

    exported = False
    try:
        db_cyl = Cylinder.query.filter(Cylinder.cylinder_id.ilike(cyl_id)).first()
        if db_cyl:
            records = Telemetry.query.filter_by(cylinder_db_id=db_cyl.id).order_by(Telemetry.timestamp.asc()).all()
            if records:
                for r in records:
                    p_bar = round(float(r.pressure_bar), 1)
                    f_lpm = round(float(r.flow_rate_lpm), 2)
                    rem_pct = round((p_bar / 200.0) * 100, 1)
                    stat = "NORMAL"
                    if p_bar <= 20.0:
                        stat = "CRITICAL"
                    elif p_bar <= 50.0:
                        stat = "LOW_PRESSURE"
                    writer.writerow([
                        cyl_id,
                        r.timestamp.isoformat() if r.timestamp else "",
                        r.timestamp.strftime("%H:%M:%S") if r.timestamp else "",
                        p_bar,
                        round(p_bar * 14.5038, 0),
                        f_lpm,
                        rem_pct,
                        stat,
                        r.data_source or "SQLITE_AUDIT_LOG"
                    ])
                exported = True
    except Exception:
        pass

    if not exported:
        for pt in telemetry_instance.history:
            writer.writerow([
                cyl_id,
                pt.get("iso_time", ""),
                pt.get("timestamp", ""),
                pt.get("pressure_bar", ""),
                pt.get("pressure_psi", ""),
                pt.get("flow_lpm", ""),
                pt.get("remaining_pct", ""),
                pt.get("status", ""),
                "LIVE HARDWARE TELEMETRY" if telemetry_instance.hardware_active else "NOMINAL AUDIT LOG"
            ])
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename=oxysense_{cyl_id.lower()}_report.csv"}
    )

def calculate_cylinder_ete(capacity_l, pressure_bar, flow_lpm):
    if pressure_bar <= 0:
        return "0h 00m (Exhausted)"
    if flow_lpm <= 0:
        return "Flow stopped"
    remaining_l = capacity_l * (pressure_bar / 200.0)
    minutes = remaining_l / flow_lpm
    hours = int(minutes // 60)
    mins = int(minutes % 60)
    return f"{hours}h {mins:02d}m"

def classify_cylinder_status(pressure_bar, is_connected=True):
    if not is_connected:
        return "SENSOR_DISCONNECTED"
    if pressure_bar <= 0.0:
        return "CRITICAL"
    if pressure_bar <= 20.0:
        return "CRITICAL"
    if pressure_bar <= 50.0:
        return "LOW_PRESSURE"
    return "NORMAL"

def process_telemetry_payload(data: dict) -> int:
    """Processes incoming ESP32 multi-cylinder telemetry (batched in a single DB transaction)."""
    now_str = datetime.now().strftime("%H:%M:%S")
    now_utc = datetime.utcnow()

    cyl_list = data.get("cylinders")
    if not cyl_list:
        if "cylinder_id" in data:
            cyl_list = [data]
        elif "pressure_bar" in data:
            data["cylinder_id"] = telemetry_instance.config["cylinder_id"]
            cyl_list = [data]
        else:
            cyl_list = []

    parsed_items = []
    updated_count = 0
    for cyl in cyl_list:
        cid = cyl.get("cylinder_id")
        if not cid:
            continue
        raw_p = float(cyl.get("pressure_bar", 0.0))
        raw_f = float(cyl.get("flow_lpm", 2.0))
        batt = max(0, min(100, int(cyl.get("battery_pct", 90))))

        # Physical constraints & Auto-Recovery:
        if raw_p < 0.0:
            p_bar = NOMINAL_REFILL_PRESSURES.get(cid, 160.0)
            f_lpm = max(0.5, raw_f)
        elif raw_p == 0.0:
            p_bar = 0.0
            f_lpm = 0.0
        else:
            p_bar = raw_p
            f_lpm = max(0.0, raw_f)

        status_calc = classify_cylinder_status(p_bar, True)
        parsed_items.append((cid, p_bar, f_lpm, batt, status_calc))

        # Update matching cylinder in MOCK_CYLINDERS
        for c in MOCK_CYLINDERS:
            if c["id"] == cid:
                c["pressure_bar"] = round(p_bar, 1)
                c["pressure_psi"] = round(p_bar * 14.5038, 1)
                c["flow_lpm"] = round(f_lpm, 2)
                c["battery_pct"] = batt
                c["status"] = status_calc
                c["ete"] = calculate_cylinder_ete(c.get("capacity_l", 660), p_bar, f_lpm)
                c["last_updated"] = f"ESP32 ({now_str})"
                updated_count += 1
                break

        # If primary cylinder, mirror to telemetry_instance
        if cid == telemetry_instance.config["cylinder_id"]:
            telemetry_instance.current_pressure_bar = p_bar
            telemetry_instance.current_flow_lpm = f_lpm
            telemetry_instance.is_sensor_connected = True
            telemetry_instance.hardware_active = True
            telemetry_instance.last_hardware_time = datetime.now()
            telemetry_instance.config["simulation_mode"] = False
            telemetry_instance.last_update = datetime.now()
            telemetry_instance.last_update_utc = datetime.now(timezone.utc)

    # Batch-persist all cylinders & telemetry points in ONE commit (prevents Postgres round-trip timeouts)
    if parsed_items:
        def _persist_batch():
            existing_map = {c.cylinder_id.upper(): c for c in Cylinder.query.all()}
            unresolved_cids = {
                a.cylinder_id.upper()
                for a in Alert.query.filter_by(is_resolved=False).all()
            }

            new_cyls = []
            for cid, p_bar, f_lpm, batt, status_calc in parsed_items:
                db_c = existing_map.get(cid.upper())
                if not db_c:
                    db_c = Cylinder(
                        cylinder_id=cid,
                        pressure_bar=round(p_bar, 1),
                        flow_rate_lpm=round(f_lpm, 2),
                        battery_percentage=batt,
                        status=status_calc,
                        data_source="HARDWARE_ESP32",
                        is_simulated=False,
                        last_updated=now_utc
                    )
                    db.session.add(db_c)
                    existing_map[cid.upper()] = db_c
                    new_cyls.append(db_c)
                else:
                    db_c.pressure_bar = round(p_bar, 1)
                    db_c.flow_rate_lpm = round(f_lpm, 2)
                    db_c.battery_percentage = batt
                    db_c.status = status_calc
                    db_c.last_updated = now_utc

            if new_cyls:
                db.session.flush()

            for cid, p_bar, f_lpm, batt, status_calc in parsed_items:
                db_c = existing_map[cid.upper()]
                db.session.add(Telemetry(
                    cylinder_db_id=db_c.id,
                    cylinder_id=db_c.cylinder_id,
                    pressure_bar=round(p_bar, 1),
                    flow_rate_lpm=round(f_lpm, 2),
                    battery_percentage=batt,
                    is_simulated=False,
                    data_source="HARDWARE_ESP32",
                    timestamp=now_utc
                ))

                if status_calc == "CRITICAL" and cid.upper() not in unresolved_cids:
                    db.session.add(Alert(
                        cylinder_db_id=db_c.id,
                        cylinder_id=cid,
                        alert_type="CRITICAL",
                        message=f"Critical pressure reserve ({p_bar:.1f} bar) on {cid}. Replacement recommended.",
                        created_at=now_utc,
                        is_resolved=False
                    ))
                    unresolved_cids.add(cid.upper())

            db.session.commit()
            prune_telemetry_older_than(hours=24)

        try:
            if has_app_context():
                _persist_batch()
            else:
                with app.app_context():
                    _persist_batch()
        except Exception:
            try:
                db.session.rollback()
            except Exception:
                pass

    return updated_count

@app.route("/api/telemetry", methods=["POST"])
@app.route("/api/telemetry/hardware-ingest", methods=["POST"])
def ingest_hardware_telemetry():
    """Hardware Ingestion Endpoint for ESP32 / HTTP."""
    if not app.config.get("TESTING") and not verify_esp32_key(request):
        return jsonify({"success": False, "error": "Unauthorized: Invalid or missing ESP32 device key."}), 401

    data = request.get_json() or {}
    updated_count = process_telemetry_payload(data)
    return jsonify({
        "success": True,
        "message": f"Processed {updated_count} cylinders from ESP32",
        "updated_cylinders": updated_count,
        "timestamp": datetime.now().strftime("%H:%M:%S")
    })

@app.route("/api/telemetry/retention", methods=["GET", "POST"])
def manage_retention():
    """Manual trigger or query to enforce 24-hour telemetry retention policy."""
    hours = request.args.get("hours", 24, type=int)
    force = request.args.get("force", "true").lower() in ("true", "1", "yes")
    deleted = prune_telemetry_older_than(hours=hours, force=force)
    total_remaining = Telemetry.query.count()
    return jsonify({
        "success": True,
        "retention_hours": hours,
        "deleted_records": deleted,
        "total_remaining_records": total_remaining,
        "timestamp": datetime.now().strftime("%H:%M:%S")
    })

hardware_bridge_state = {
    "detected_port": None,
    "status": "disconnected",  # "connected", "busy", "disconnected"
    "message": "No ESP32 connected"
}

def auto_hardware_serial_worker():
    """
    Automatic Serial Bridge Worker:
    Continuously monitors physical USB UART (CP210x, CH340, FTDI) and configured ports.
    Auto-connects as soon as ESP32 is plugged in; auto-disconnects when unplugged.
    """
    if not serial:
        return

    last_busy_alert_time = 0.0

    while True:
        try:
            target_port = None
            is_physical_usb = False
            ports = list(serial.tools.list_ports.comports())

            # 1. Prioritize physical USB cable if connected (CP210x, CH340, FTDI, etc.)
            for p in ports:
                desc = (p.description or "").lower()
                hwid = (getattr(p, "hwid", "") or "").lower()
                if any(k in desc or k in hwid for k in ("cp210", "ch340", "ftdi", "usb serial", "usb-serial", "prolific")):
                    target_port = p.device
                    is_physical_usb = True
                    break

            # 2. Check explicit env override (e.g. ESP32_PORT=COM10 in .env) if no USB detected
            if not target_port:
                env_port = os.environ.get("ESP32_PORT", "").strip().upper()
                if env_port:
                    for p in ports:
                        if p.device.upper() == env_port:
                            target_port = p.device
                            is_physical_usb = False
                            break

            # 3. Check Bluetooth ESP32 outgoing port (COM10 default or standard BT link)
            if not target_port:
                for p in ports:
                    if p.device.upper() == 'COM10':
                        target_port = 'COM10'
                        is_physical_usb = False
                        break

            if not target_port:
                hardware_bridge_state["detected_port"] = None
                hardware_bridge_state["status"] = "disconnected"
                hardware_bridge_state["message"] = "No physical or Bluetooth ESP32 detected"
                time.sleep(2.0)
                continue

            hardware_bridge_state["detected_port"] = target_port

            # Attempt to open serial port without toggling DTR/RTS (prevents ESP32 auto-reset loop)
            try:
                ser = serial.Serial()
                ser.port = target_port
                ser.baudrate = 115200
                ser.timeout = 2
                ser.dtr = False
                ser.rts = False
                ser.open()
            except (serial.SerialException, PermissionError, OSError) as port_err:
                err_str = str(port_err).lower()
                if "access is denied" in err_str or "permission" in err_str or isinstance(port_err, PermissionError):
                    hardware_bridge_state["status"] = "busy"
                    hardware_bridge_state["message"] = f"{target_port} is busy. Close Arduino Serial Monitor."
                    now_ts = time.time()
                    if now_ts - last_busy_alert_time > 5.0:
                        print(f"[OxySense Auto-Bridge] {target_port} is busy (close Arduino Serial Monitor). Retrying...", flush=True)
                        last_busy_alert_time = now_ts
                else:
                    hardware_bridge_state["status"] = "disconnected"
                    hardware_bridge_state["message"] = f"{target_port} disconnected or unreachable."
                time.sleep(2.0)
                continue

            with ser:
                hardware_bridge_state["status"] = "connected"
                hardware_bridge_state["message"] = f"Connected on {target_port}"
                print(f"[OxySense Auto-Bridge] Connected to ESP32 on {target_port}!")
                consecutive_timeouts = 0
                while True:
                    line = ser.readline().decode("utf-8", errors="ignore").strip()
                    if not line:
                        consecutive_timeouts += 1
                        # Allow up to 20s silence (10 * 2s) so Wi-Fi/TLS handshakes never trigger false reconnect/reset
                        if consecutive_timeouts >= 10:
                            print(f"[OxySense Auto-Bridge] No data received on {target_port} for 20s. Reconnecting...")
                            break
                        continue
                    consecutive_timeouts = 0
                    if line.startswith("{") and line.endswith("}"):
                        try:
                            payload = json.loads(line)
                            process_telemetry_payload(payload)
                        except json.JSONDecodeError:
                            pass
        except (serial.SerialException, OSError):
            hardware_bridge_state["status"] = "disconnected"
            hardware_bridge_state["message"] = "ESP32 disconnected."
            time.sleep(1.5)
        except Exception:
            hardware_bridge_state["status"] = "disconnected"
            time.sleep(1.5)

@app.route("/<path:path>")
def catch_all_views(path):
    if path.startswith("api/") and not path.startswith("api/index"):
        return jsonify({"success": False, "error": f"API endpoint /{path} not found"}), 404
    return render_template("index.html")

# Start background auto-hardware serial worker (disabled in serverless environments like Vercel)
if not os.environ.get("VERCEL"):
    _serial_thread = threading.Thread(target=auto_hardware_serial_worker, daemon=True)
    _serial_thread.start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
