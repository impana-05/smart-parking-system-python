"""
database.py – PARKSMART Smart Parking Management System
Handles all SQLite database creation and operations.
"""

import sqlite3
import os
from datetime import datetime

# ─── Database path ──────────────────────────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(__file__), "parksmart.db")


def get_connection():
    """Return a new SQLite connection with row_factory for dict-like rows."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ─── Initialisation ──────────────────────────────────────────────────────────

def init_db():
    """Create all tables and seed default data if they do not already exist."""
    conn = get_connection()
    cur = conn.cursor()

    # users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT    UNIQUE NOT NULL,
            password TEXT    NOT NULL,
            role     TEXT    NOT NULL
        )
    """)

    # parking_slots table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS parking_slots (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            slot_number    TEXT    UNIQUE NOT NULL,
            vehicle_type   TEXT    NOT NULL,
            status         TEXT    NOT NULL DEFAULT 'Free',
            vehicle_number TEXT
        )
    """)

    # parking_records table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS parking_records (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_number TEXT    NOT NULL,
            vehicle_type   TEXT    NOT NULL,
            slot_number    TEXT    NOT NULL,
            entry_time     TEXT    NOT NULL,
            exit_time      TEXT,
            duration       TEXT,
            charge         REAL,
            status         TEXT    NOT NULL DEFAULT 'Active'
        )
    """)

    conn.commit()

    # Seed default users (only if none exist)
    users = cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if users == 0:
        cur.executemany(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            [
                ("attendant", "attendant123", "attendant"),
                ("manager",   "manager123",   "manager"),
            ],
        )
        conn.commit()

    # Seed 10 default parking slots (idempotent – uses INSERT OR IGNORE)
    default_slots = (
        [("C01", "Car"), ("C02", "Car"), ("C03", "Car"), ("C04", "Car"), ("C05", "Car")]
        + [("B01", "Bike"), ("B02", "Bike"), ("B03", "Bike"), ("B04", "Bike"), ("B05", "Bike")]
    )
    cur.executemany(
        "INSERT OR IGNORE INTO parking_slots (slot_number, vehicle_type, status) VALUES (?, ?, 'Free')",
        default_slots,
    )
    conn.commit()
    conn.close()


# ─── User / Auth helpers ─────────────────────────────────────────────────────

def get_user(username: str):
    """Return the user row for *username*, or None if not found."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return row


# ─── Parking Slot helpers ─────────────────────────────────────────────────────

def get_all_slots():
    """Return all parking slots ordered by slot_number."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM parking_slots ORDER BY slot_number"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_free_slot(vehicle_type: str):
    """Return the first free slot for the given vehicle_type, or None."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM parking_slots WHERE vehicle_type = ? AND status = 'Free' ORDER BY slot_number LIMIT 1",
        (vehicle_type,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def set_slot_occupied(slot_number: str, vehicle_number: str):
    """Mark a slot as Occupied and record the vehicle number."""
    conn = get_connection()
    conn.execute(
        "UPDATE parking_slots SET status = 'Occupied', vehicle_number = ? WHERE slot_number = ?",
        (vehicle_number, slot_number),
    )
    conn.commit()
    conn.close()


def set_slot_free(slot_number: str):
    """Mark a slot as Free and clear the vehicle number."""
    conn = get_connection()
    conn.execute(
        "UPDATE parking_slots SET status = 'Free', vehicle_number = NULL WHERE slot_number = ?",
        (slot_number,),
    )
    conn.commit()
    conn.close()


def get_slot_counts():
    """Return a dict with total, free, occupied counts for Car and Bike."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT vehicle_type, status, COUNT(*) AS cnt FROM parking_slots GROUP BY vehicle_type, status"
    ).fetchall()
    conn.close()

    counts = {
        "total": 0, "free": 0, "occupied": 0,
        "car_free": 0, "car_occupied": 0,
        "bike_free": 0, "bike_occupied": 0,
    }
    for r in rows:
        counts["total"] += r["cnt"]
        if r["status"] == "Free":
            counts["free"] += r["cnt"]
            if r["vehicle_type"] == "Car":
                counts["car_free"] = r["cnt"]
            else:
                counts["bike_free"] = r["cnt"]
        else:
            counts["occupied"] += r["cnt"]
            if r["vehicle_type"] == "Car":
                counts["car_occupied"] = r["cnt"]
            else:
                counts["bike_occupied"] = r["cnt"]
    return counts


# ─── Parking Record helpers ───────────────────────────────────────────────────

def add_parking_record(vehicle_number: str, vehicle_type: str, slot_number: str, entry_time: str):
    """Insert a new active parking record."""
    conn = get_connection()
    conn.execute(
        """INSERT INTO parking_records
           (vehicle_number, vehicle_type, slot_number, entry_time, status)
           VALUES (?, ?, ?, ?, 'Active')""",
        (vehicle_number.upper(), vehicle_type, slot_number, entry_time),
    )
    conn.commit()
    conn.close()


def get_active_record(vehicle_number: str):
    """Return the active parking record for *vehicle_number*, or None."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM parking_records WHERE vehicle_number = ? AND status = 'Active'",
        (vehicle_number.upper(),),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def is_vehicle_parked(vehicle_number: str) -> bool:
    """Return True if the vehicle is currently parked."""
    return get_active_record(vehicle_number) is not None


def close_parking_record(vehicle_number: str, exit_time: str, duration: str, charge: float):
    """Update the parking record on exit."""
    conn = get_connection()
    conn.execute(
        """UPDATE parking_records
           SET exit_time = ?, duration = ?, charge = ?, status = 'Completed'
           WHERE vehicle_number = ? AND status = 'Active'""",
        (exit_time, duration, charge, vehicle_number.upper()),
    )
    conn.commit()
    conn.close()


def get_all_active_records():
    """Return all currently active parking records."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM parking_records WHERE status = 'Active' ORDER BY entry_time DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_recent_entries(limit: int = 5):
    """Return the most recent active parking entries."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM parking_records WHERE status = 'Active' ORDER BY entry_time DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_parking_history():
    """Return all completed parking transactions, newest first."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM parking_records WHERE status = 'Completed' ORDER BY exit_time DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_total_revenue():
    """Return the total revenue from completed transactions."""
    conn = get_connection()
    row = conn.execute(
        "SELECT COALESCE(SUM(charge), 0) AS total FROM parking_records WHERE status = 'Completed'"
    ).fetchone()
    conn.close()
    return row["total"]
