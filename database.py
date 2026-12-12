from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

# Store the SQLite database file right inside the QR_Sentinel project root
DB_PATH = Path(__file__).resolve().parent / "qr_sentinel.db"


def get_connection() -> sqlite3.Connection:
    """Opens a SQLite connection with dictionary-style row access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Creates the scan_history table if it does not already exist."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scan_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                scan_type TEXT NOT NULL,
                url TEXT NOT NULL,
                verdict TEXT NOT NULL,
                confidence REAL NOT NULL,
                features_json TEXT
            )
        """)
        conn.commit()


def save_scan(
    scan_type: str,
    url: str,
    verdict: str,
    confidence: float,
    features: dict | None = None,
) -> dict:
    """
    Saves a completed scan result into SQLite and returns the formatted record
    matching the frontend/backend JSON contract.
    """
    init_db()
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    features_str = json.dumps(features or {})

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO scan_history (timestamp, scan_type, url, verdict, confidence, features_json)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (timestamp, scan_type, url, verdict, confidence, features_str),
        )
        conn.commit()
        record_id = cursor.lastrowid

    return {
        "id": record_id,
        "timestamp": timestamp,
        "scan_type": scan_type,
        "url": url,
        "verdict": verdict,
        "confidence": confidence,
        "features": features or {},
    }


def get_recent_scans(limit: int = 20) -> list[dict]:
    """Fetches the most recent scan records for GET /api/history."""
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, timestamp, scan_type, url, verdict, confidence, features_json
            FROM scan_history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    results = []
    for row in rows:
        results.append({
            "id": row["id"],
            "timestamp": row["timestamp"],
            "scan_type": row["scan_type"],
            "url": row["url"],
            "verdict": row["verdict"],
            "confidence": row["confidence"],
            "features": json.loads(row["features_json"]) if row["features_json"] else {},
        })
    return results


def clear_history() -> None:
    """Deletes all saved scan records for DELETE /api/history."""
    init_db()
    with get_connection() as conn:
        conn.execute("DELETE FROM scan_history")
        conn.commit()