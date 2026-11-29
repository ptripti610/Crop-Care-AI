import sqlite3
import json
from pathlib import Path
from datetime import datetime

# Database file path
DB_PATH = Path(__file__).parent / "crop_care_ai.db"


# Database connection
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Initialize database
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
                feature, input_data, result,
                confidence, image_name, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            feature,
            json.dumps(
                input_data,
                ensure_ascii=False,
                default=str
            ),
            str(result),
            confidence,
            image_name,
            created_at
        ))
        conn.commit()


# Get all history
def get_all_history():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM prediction_history
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


# Count total records
def get_total_records():
    with get_connection() as conn:
        row = conn.execute("""
            SELECT COUNT(*) AS total
            FROM prediction_history
        """).fetchone()

        return row["total"]


# Reset numbering only when history becomes empty
def reset_history_numbering(conn):
    remaining = conn.execute("""
        SELECT COUNT(*)
        FROM prediction_history
    """).fetchone()[0]

    if remaining == 0:
        conn.execute("""
            DELETE FROM sqlite_sequence
            WHERE name = 'prediction_history'
        """)


# Delete individual record
def delete_record(record_id):
    with get_connection() as conn:

        conn.execute("""
            DELETE FROM prediction_history
            WHERE id = ?
        """, (record_id,))

        reset_history_numbering(conn)
        conn.commit()


# Delete all history
def delete_all_history():
    with get_connection() as conn:

        conn.execute("""
            DELETE FROM prediction_history
        """)

        reset_history_numbering(conn)
        conn.commit()


# Automatically initialize database
initialize_database()
