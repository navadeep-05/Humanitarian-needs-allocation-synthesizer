"""Persistent database layer for citizen household requests (PostgreSQL with SQLite fallback)."""

from __future__ import annotations

import os
import sqlite3
import uuid
from pathlib import Path
from typing import Any, Dict, List

from src.config import PROJECT_ROOT
from src.intake import parse_household_text_request

SQLITE_DB_PATH = PROJECT_ROOT / "data" / "humanitarian_needs.db"


def _get_database_url() -> str:
    return os.getenv("DATABASE_URL", "").strip()


def _init_sqlite(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS citizen_requests (
            request_id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            state TEXT NOT NULL,
            district TEXT NOT NULL,
            village TEXT NOT NULL,
            household_size INTEGER NOT NULL,
            vulnerable_members INTEGER NOT NULL,
            water_liters_needed REAL NOT NULL,
            food_kits_needed INTEGER NOT NULL,
            medical_kits_needed INTEGER NOT NULL,
            shelter_kits_needed INTEGER NOT NULL,
            urgency_level TEXT NOT NULL,
            urgency_score REAL NOT NULL,
            request_status TEXT NOT NULL,
            message TEXT NOT NULL,
            water INTEGER NOT NULL,
            food INTEGER NOT NULL,
            medical_help INTEGER NOT NULL,
            shelter INTEGER NOT NULL,
            floods INTEGER NOT NULL
        )
        """
    )
    conn.commit()


def _init_postgres(conn: Any) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS citizen_requests (
                request_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                state TEXT NOT NULL,
                district TEXT NOT NULL,
                village TEXT NOT NULL,
                household_size INTEGER NOT NULL,
                vulnerable_members INTEGER NOT NULL,
                water_liters_needed DOUBLE PRECISION NOT NULL,
                food_kits_needed INTEGER NOT NULL,
                medical_kits_needed INTEGER NOT NULL,
                shelter_kits_needed INTEGER NOT NULL,
                urgency_level TEXT NOT NULL,
                urgency_score DOUBLE PRECISION NOT NULL,
                request_status TEXT NOT NULL,
                message TEXT NOT NULL,
                water INTEGER NOT NULL,
                food INTEGER NOT NULL,
                medical_help INTEGER NOT NULL,
                shelter INTEGER NOT NULL,
                floods INTEGER NOT NULL
            )
            """
        )
    conn.commit()


def _get_connection():
    db_url = _get_database_url()
    if db_url.startswith("postgres://") or db_url.startswith("postgresql://"):
        import psycopg2

        conn = psycopg2.connect(db_url)
        _init_postgres(conn)
        return conn, "postgres"

    SQLITE_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(SQLITE_DB_PATH))
    conn.row_factory = sqlite3.Row
    _init_sqlite(conn)
    return conn, "sqlite"


def insert_citizen_requests(raw_requests: List[Dict[str, Any]]) -> int:
    """Parse and insert new citizen requests without duplicates (by request_id)."""
    if not raw_requests:
        return 0

    conn, kind = _get_connection()
    inserted = 0
    try:
        for idx, req in enumerate(raw_requests, start=1):
            req_id = str(req.get("request_id") or f"REQ-USR-{uuid.uuid4().hex[:8].upper()}-{idx}")
            parsed = parse_household_text_request(
                text=str(req.get("text", "")),
                state=str(req.get("state", "Andhra Pradesh")),
                district=str(req.get("district", "Unknown")),
                village=str(req.get("village", "Local Area")),
                household_size=int(req.get("household_size", 4)),
                vulnerable_members=int(req.get("vulnerable_members", 1)),
                request_id=req_id,
            )
            cols = [
                "request_id", "timestamp", "state", "district", "village",
                "household_size", "vulnerable_members", "water_liters_needed",
                "food_kits_needed", "medical_kits_needed", "shelter_kits_needed",
                "urgency_level", "urgency_score", "request_status", "message",
                "water", "food", "medical_help", "shelter", "floods",
            ]
            vals = [parsed[c] for c in cols]

            if kind == "postgres":
                placeholders = ", ".join(["%s"] * len(cols))
                sql = (
                    f"INSERT INTO citizen_requests ({', '.join(cols)}) VALUES ({placeholders}) "
                    "ON CONFLICT (request_id) DO NOTHING"
                )
                with conn.cursor() as cur:
                    cur.execute(sql, vals)
                    inserted += cur.rowcount
            else:
                placeholders = ", ".join(["?"] * len(cols))
                sql = (
                    f"INSERT OR IGNORE INTO citizen_requests ({', '.join(cols)}) VALUES ({placeholders})"
                )
                cur = conn.execute(sql, vals)
                inserted += cur.rowcount
        conn.commit()
    finally:
        conn.close()
    return inserted


def fetch_all_citizen_requests() -> List[Dict[str, Any]]:
    """Fetch all persisted citizen requests from the database."""
    conn, kind = _get_connection()
    try:
        if kind == "postgres":
            import psycopg2.extras

            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute("SELECT * FROM citizen_requests ORDER BY timestamp DESC")
                return [dict(row) for row in cur.fetchall()]
        else:
            rows = conn.execute("SELECT * FROM citizen_requests ORDER BY timestamp DESC").fetchall()
            return [dict(row) for row in rows]
    finally:
        conn.close()


def clear_citizen_requests() -> None:
    """Delete all stored citizen requests."""
    conn, kind = _get_connection()
    try:
        if kind == "postgres":
            with conn.cursor() as cur:
                cur.execute("DELETE FROM citizen_requests")
        else:
            conn.execute("DELETE FROM citizen_requests")
        conn.commit()
    finally:
        conn.close()
