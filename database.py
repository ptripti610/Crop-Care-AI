import sqlite3
import json
from datetime import datetime
from pathlib import Path

# Database file will be created automatically
DB_PATH = Path(__file__).parent / "crop_care_ai.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prediction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                feature TEXT NOT NULL,
                input_data TEXT,
                result TEXT NOT NULL,
                confidence REAL,
                image_name TEXT,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()


# Save prediction or recommendation
def save_record(
    feature,
    input_data,
    result,
    confidence=None,
    image_name=None
):
    created_at = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO prediction_history (
                feature,
                input_data,
                result,
                confidence,
                image_name,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            feature,
            json.dumps(input_data, ensure_ascii=False, default=str),
            str(result),
            confidence,
            image_name,
            created_at
        ))
        conn.commit()


# Get all saved history
def get_all_history():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM prediction_history
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


# Get history of a particular feature
def get_feature_history(feature):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM prediction_history
            WHERE feature = ?
            ORDER BY id DESC
        """, (feature,)).fetchall()

        return [dict(row) for row in rows]


# Count total saved records
def get_total_records():
    with get_connection() as conn:
        result = conn.execute("""
            SELECT COUNT(*) AS total
            FROM prediction_history
        """).fetchone()

        return result["total"]


# Initialize database automatically
initialize_database()
