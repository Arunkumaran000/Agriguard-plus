
import sqlite3
import json

from pathlib import Path
from datetime import datetime

# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "agrisense.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_connection():

    conn = sqlite3.connect(
        DB_PATH,
        timeout=10
    )

    conn.row_factory = sqlite3.Row

    return conn


# ==========================================
# INITIALIZE DATABASE
# ==========================================

def initialize_database():

    conn = get_connection()

    try:

        conn.execute("PRAGMA journal_mode=WAL")

        conn.execute("""

            CREATE TABLE IF NOT EXISTS sensor_readings (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                timestamp TEXT NOT NULL,

                field_id TEXT NOT NULL,

                temperature REAL,

                humidity REAL,

                moisture REAL,

                soil_temperature REAL,

                nitrogen REAL,

                phosphorus REAL,

                potassium REAL,

                ph REAL,

                ec REAL,

                rainfall REAL,

                crop TEXT,

                soil_type TEXT

            )

        """)

        conn.execute("""

            CREATE TABLE IF NOT EXISTS analysis_reports (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                timestamp TEXT NOT NULL,

                field_id TEXT NOT NULL,

                crop TEXT,

                overall_status TEXT,

                report_json TEXT NOT NULL

            )

        """)

        conn.execute("""

            CREATE TABLE IF NOT EXISTS leaf_records (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                timestamp TEXT NOT NULL,

                field_id TEXT NOT NULL,

                crop TEXT,

                disease TEXT,

                confidence REAL,

                status TEXT,

                image_path TEXT

            )

        """)

        conn.execute("""

            CREATE INDEX IF NOT EXISTS idx_sensor_time

            ON sensor_readings(field_id, timestamp)

        """)

        conn.commit()

        print("AgriSense database initialized successfully")

    finally:

        conn.close()


# ==========================================
# SAVE SENSOR READINGS
# ==========================================

def save_sensor_data(data, field_id="FIELD_01"):

    timestamp = datetime.now().isoformat()

    conn = get_connection()

    try:

        cursor = conn.execute("""

            INSERT INTO sensor_readings (

                timestamp,
                field_id,
                temperature,
                humidity,
                moisture,
                soil_temperature,
                nitrogen,
                phosphorus,
                potassium,
                ph,
                ec,
                rainfall,
                crop,
                soil_type

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

        """, (

            timestamp,
            field_id,

            data.get("temperature"),
            data.get("humidity"),
            data.get("moisture"),
            data.get("soil_temperature"),

            data.get("N"),
            data.get("P"),
            data.get("K"),

            data.get("ph"),
            data.get("ec"),
            data.get("rainfall"),

            data.get("crop"),
            data.get("soil_type")

        ))

        conn.commit()

        return cursor.lastrowid

    finally:

        conn.close()


# ==========================================
# SAVE COMPLETE AI REPORT
# ==========================================

def save_analysis_report(report, field_id="FIELD_01"):

    conn = get_connection()

    try:

        cursor = conn.execute("""

            INSERT INTO analysis_reports (

                timestamp,
                field_id,
                crop,
                overall_status,
                report_json

            )

            VALUES (?, ?, ?, ?, ?)

        """, (

            datetime.now().isoformat(),

            field_id,

            report.get("selected_crop"),

            report.get("overall_status"),

            json.dumps(report, default=str)

        ))

        conn.commit()

        return cursor.lastrowid

    finally:

        conn.close()


# ==========================================
# SAVE LEAF DISEASE RECORD
# ==========================================

def save_leaf_record(
    result,
    image_path=None,
    field_id="FIELD_01"
):

    if not result.get("success"):

        return None

    conn = get_connection()

    try:

        cursor = conn.execute("""

            INSERT INTO leaf_records (

                timestamp,
                field_id,
                crop,
                disease,
                confidence,
                status,
                image_path

            )

            VALUES (?, ?, ?, ?, ?, ?, ?)

        """, (

            datetime.now().isoformat(),

            field_id,

            result.get("crop"),

            result.get("disease"),

            result.get("confidence"),

            result.get("status"),

            str(image_path) if image_path else None

        ))

        conn.commit()

        return cursor.lastrowid

    finally:

        conn.close()


# ==========================================
# GET LATEST SENSOR READING
# ==========================================

def get_latest_reading(field_id="FIELD_01"):

    conn = get_connection()

    try:

        row = conn.execute("""

            SELECT *

            FROM sensor_readings

            WHERE field_id = ?

            ORDER BY timestamp DESC, id DESC

            LIMIT 1

        """, (field_id,)).fetchone()

        return dict(row) if row else None

    finally:

        conn.close()


# ==========================================
# GET HISTORICAL SENSOR DATA
# ==========================================

def get_sensor_history(
    limit=100,
    field_id="FIELD_01"
):

    conn = get_connection()

    try:

        rows = conn.execute("""

            SELECT *

            FROM sensor_readings

            WHERE field_id = ?

            ORDER BY timestamp DESC, id DESC

            LIMIT ?

        """, (

            field_id,
            int(limit)

        )).fetchall()

        return [
            dict(row)
            for row in reversed(rows)
        ]

    finally:

        conn.close()


# ==========================================
# GET DATABASE STATISTICS
# ==========================================

def get_database_stats():

    conn = get_connection()

    try:

        sensor_count = conn.execute(

            "SELECT COUNT(*) FROM sensor_readings"

        ).fetchone()[0]

        report_count = conn.execute(

            "SELECT COUNT(*) FROM analysis_reports"

        ).fetchone()[0]

        leaf_count = conn.execute(

            "SELECT COUNT(*) FROM leaf_records"

        ).fetchone()[0]

        return {

            "sensor_readings": sensor_count,

            "analysis_reports": report_count,

            "leaf_records": leaf_count

        }

    finally:

        conn.close()
