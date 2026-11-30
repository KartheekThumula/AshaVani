"""SQLite persistence layer with pre-seeded ASHA maternal records."""

import json
import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_DB_PATH = os.getenv("ASHAVANI_DB_PATH", "data/ashavani.db")


def get_connection() -> sqlite3.Connection:
    db_path = Path(DEFAULT_DB_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            ward TEXT NOT NULL,
            pregnancy_month INTEGER,
            last_weight_kg REAL,
            last_bp_sys INTEGER,
            last_bp_dia INTEGER,
            last_risk_level TEXT DEFAULT 'GREEN',
            updated_at TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            patient_name TEXT NOT NULL,
            ward TEXT,
            pregnancy_month INTEGER,
            weight_kg REAL,
            bp_sys INTEGER,
            bp_dia INTEGER,
            hemoglobin REAL,
            symptoms_json TEXT NOT NULL,
            medicines_json TEXT NOT NULL,
            risk_level TEXT NOT NULL,
            risk_reasons_json TEXT NOT NULL,
            raw_transcript TEXT NOT NULL,
            language TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visit_id INTEGER,
            patient_id INTEGER,
            patient_name TEXT NOT NULL,
            ward TEXT,
            channel TEXT NOT NULL,
            recipient TEXT NOT NULL,
            risk_level TEXT NOT NULL,
            summary TEXT NOT NULL,
            followup_due TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    # Seed the 3 default mock patients if table is empty
    cur.execute("SELECT COUNT(*) FROM patients")
    if cur.fetchone()[0] == 0:
        now_iso = datetime.now(timezone.utc).isoformat()
        seed_patients = [
            ("Sunita Devi", "Ward 4", 7, 53.0, 122, 80, "GREEN", now_iso),
            ("Lakshmi Rao", "Ward 2", 5, 51.5, 118, 76, "GREEN", now_iso),
            ("Kavita Bai", "Ward 1", 8, 57.0, 132, 86, "AMBER", now_iso),
        ]
        cur.executemany(
            """
            INSERT INTO patients (
                name, ward, pregnancy_month, last_weight_kg,
                last_bp_sys, last_bp_dia, last_risk_level, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            seed_patients,
        )

    conn.commit()
    conn.close()


def list_patients() -> List[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    patients = [
        dict(row)
        for row in cur.execute(
            "SELECT * FROM patients ORDER BY CASE last_risk_level WHEN 'RED' THEN 0 WHEN 'AMBER' THEN 1 ELSE 2 END, id ASC"
        ).fetchall()
    ]

    for p in patients:
        visits = cur.execute(
            "SELECT * FROM visits WHERE patient_id = ? ORDER BY id DESC LIMIT 5",
            (p["id"],),
        ).fetchall()
        formatted_visits = []
        for v in visits:
            vd = dict(v)
            vd["symptoms"] = json.loads(vd.pop("symptoms_json", "[]"))
            vd["medicines_given"] = json.loads(vd.pop("medicines_json", "[]"))
            vd["risk_reasons"] = json.loads(vd.pop("risk_reasons_json", "[]"))
            formatted_visits.append(vd)
        p["recent_visits"] = formatted_visits

    conn.close()
    return patients


def create_patient(
    name: str,
    ward: str = "Ward 1",
    pregnancy_month: Optional[int] = None,
) -> Dict[str, Any]:
    conn = get_connection()
    cur = conn.cursor()
    now_iso = datetime.now(timezone.utc).isoformat()
    cur.execute(
        """
        INSERT INTO patients (name, ward, pregnancy_month, last_risk_level, updated_at)
        VALUES (?, ?, ?, 'GREEN', ?)
        """,
        (name.strip(), ward or "Ward 1", pregnancy_month, now_iso),
    )
    patient_id = cur.lastrowid
    conn.commit()
    row = dict(cur.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone())
    conn.close()
    return row


def find_patient_by_id(patient_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    row = conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def save_visit_and_optional_alert(
    visit_data: Dict[str, Any],
    send_alert: bool = False,
) -> Dict[str, Any]:
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now(timezone.utc)
    now_iso = now.isoformat()

    patient_id = visit_data.get("patient_id")
    patient_name = (visit_data.get("patient_name") or "Unknown Patient").strip()
    ward = visit_data.get("ward") or "Ward 1"
    pregnancy_month = visit_data.get("pregnancy_month")

    # Auto-create patient record if not linked yet
    if not patient_id:
        cur.execute(
            """
            INSERT INTO patients (name, ward, pregnancy_month, last_risk_level, updated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (patient_name, ward, pregnancy_month, visit_data.get("risk_level", "GREEN"), now_iso),
        )
        patient_id = cur.lastrowid

    cur.execute(
        """
        INSERT INTO visits (
            patient_id, patient_name, ward, pregnancy_month,
            weight_kg, bp_sys, bp_dia, hemoglobin,
            symptoms_json, medicines_json, risk_level, risk_reasons_json,
            raw_transcript, language, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            patient_id,
            patient_name,
            ward,
            pregnancy_month,
            visit_data.get("weight_kg"),
            visit_data.get("bp_systolic"),
            visit_data.get("bp_diastolic"),
            visit_data.get("hemoglobin"),
            json.dumps(visit_data.get("symptoms") or []),
            json.dumps(visit_data.get("medicines_given") or []),
            visit_data.get("risk_level", "GREEN"),
            json.dumps(visit_data.get("risk_reasons") or []),
            visit_data.get("raw_transcript", ""),
            visit_data.get("language", "hi-IN"),
            now_iso,
        ),
    )
    visit_id = cur.lastrowid

    # Update patient's latest summary fields
    cur.execute(
        """
        UPDATE patients
        SET ward = COALESCE(?, ward),
            pregnancy_month = COALESCE(?, pregnancy_month),
            last_weight_kg = COALESCE(?, last_weight_kg),
            last_bp_sys = COALESCE(?, last_bp_sys),
            last_bp_dia = COALESCE(?, last_bp_dia),
            last_risk_level = ?,
            updated_at = ?
        WHERE id = ?
        """,
        (
            ward,
            pregnancy_month,
            visit_data.get("weight_kg"),
            visit_data.get("bp_systolic"),
            visit_data.get("bp_diastolic"),
            visit_data.get("risk_level", "GREEN"),
            now_iso,
            patient_id,
        ),
    )

    alert_record = None
    if send_alert:
        risk_level = visit_data.get("risk_level", "GREEN")
        bp_str = (
            f"{visit_data['bp_systolic']}/{visit_data['bp_diastolic']} mmHg"
            if visit_data.get("bp_systolic") and visit_data.get("bp_diastolic")
            else "BP not recorded"
        )
        symptoms = ", ".join(visit_data.get("symptoms") or []) or "None"
        reasons = "; ".join(visit_data.get("risk_reasons") or []) or "Routine review"
        followup_due = (now + timedelta(hours=48)).isoformat()
        summary = (
            f"[{risk_level} REFERRAL] {patient_name} ({ward}, Month {pregnancy_month or '?'}): "
            f"BP {bp_str}, Weight {visit_data.get('weight_kg') or '?'} kg, "
            f"Symptoms: {symptoms}. Flag: {reasons}."
        )
        cur.execute(
            """
            INSERT INTO alerts (
                visit_id, patient_id, patient_name, ward, channel,
                recipient, risk_level, summary, followup_due, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                visit_id,
                patient_id,
                patient_name,
                ward,
                "WhatsApp + SMS (Simulated)",
                "PHC Nurse — Primary Health Centre",
                risk_level,
                summary,
                followup_due,
                now_iso,
            ),
        )
        alert_id = cur.lastrowid
        alert_record = dict(cur.execute("SELECT * FROM alerts WHERE id = ?", (alert_id,)).fetchone())

    conn.commit()
    conn.close()

    return {
        "visit_id": visit_id,
        "patient_id": patient_id,
        "alert": alert_record,
    }


def list_alerts() -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT 50").fetchall()
    conn.close()
    return [dict(r) for r in rows]