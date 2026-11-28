"""
parking.py – PARKSMART Smart Parking Management System
Encapsulates all business logic for vehicle entry, exit and charge calculation.
"""

import math
from datetime import datetime

import database as db


# ─── Constants ───────────────────────────────────────────────────────────────

DATETIME_FMT  = "%Y-%m-%d %H:%M:%S"
BASE_CHARGE   = 20       # Rs. for first hour
EXTRA_PER_HR  = 10       # Rs. per additional hour
MAX_CHARGE    = 100      # Rs. cap


# ─── Charge calculation ───────────────────────────────────────────────────────

def calculate_charge(entry_time_str: str, exit_time_str: str) -> dict:
    """
    Compute parking duration and charge.

    Returns a dict with keys:
        entry_time, exit_time, duration_str, total_hours, charge, error
    """
    result = {
        "entry_time":    entry_time_str,
        "exit_time":     exit_time_str,
        "duration_str":  None,
        "total_hours":   0,
        "charge":        0.0,
        "error":         None,
    }

    try:
        entry_dt = datetime.strptime(entry_time_str, DATETIME_FMT)
        exit_dt  = datetime.strptime(exit_time_str,  DATETIME_FMT)
    except ValueError as exc:
        result["error"] = f"Invalid datetime format: {exc}"
        return result

    if exit_dt <= entry_dt:
        result["error"] = "Exit time must be later than entry time."
        return result

    # Duration in fractional hours
    delta_seconds = (exit_dt - entry_dt).total_seconds()
    fractional_hours = delta_seconds / 3600

    # Ceiling → part of an hour counts as full hour
    total_hours = math.ceil(fractional_hours)

    # Build human-readable duration string
    total_minutes = int(delta_seconds // 60)
    hours_part    = total_minutes // 60
    mins_part     = total_minutes  % 60
    duration_str  = f"{hours_part}h {mins_part}m"

    # Apply formula
    raw_charge = BASE_CHARGE + (total_hours - 1) * EXTRA_PER_HR
    charge     = min(raw_charge, MAX_CHARGE)

    result["duration_str"] = duration_str
    result["total_hours"]  = total_hours
    result["charge"]       = float(charge)
    return result


# ─── Vehicle Entry ───────────────────────────────────────────────────────────

def park_vehicle(vehicle_number: str, vehicle_type: str) -> dict:
    """
    Park a vehicle.

    Returns {"success": bool, "message": str, "slot": str | None}
    """
    vehicle_number = vehicle_number.strip().upper()

    if not vehicle_number:
        return {"success": False, "message": "Vehicle number cannot be empty.", "slot": None}

    # Check duplicate
    if db.is_vehicle_parked(vehicle_number):
        return {
            "success": False,
            "message": f"Vehicle {vehicle_number} is already parked in the facility.",
            "slot": None,
        }

    # Find first free slot
    slot = db.get_free_slot(vehicle_type)
    if not slot:
        return {
            "success": False,
            "message": f"No free {vehicle_type} slots available at the moment.",
            "slot": None,
        }

    entry_time = datetime.now().strftime(DATETIME_FMT)

    # Update DB
    db.set_slot_occupied(slot["slot_number"], vehicle_number)
    db.add_parking_record(vehicle_number, vehicle_type, slot["slot_number"], entry_time)

    return {
        "success": True,
        "message": (
            f"✅ Vehicle {vehicle_number} parked successfully in slot {slot['slot_number']}."
        ),
        "slot": slot["slot_number"],
    }


# ─── Vehicle Exit ─────────────────────────────────────────────────────────────

def preview_exit(vehicle_number: str, exit_time_str: str) -> dict:
    """
    Calculate charges for a vehicle without committing the exit.

    Returns the calculation dict (same keys as calculate_charge, plus record details).
    """
    vehicle_number = vehicle_number.strip().upper()

    record = db.get_active_record(vehicle_number)
    if not record:
        return {
            "error": f"Vehicle {vehicle_number} is not currently parked or was not found.",
            "charge": None,
        }

    calc = calculate_charge(record["entry_time"], exit_time_str)
    if calc["error"]:
        return calc

    calc["vehicle_number"] = record["vehicle_number"]
    calc["vehicle_type"]   = record["vehicle_type"]
    calc["slot_number"]    = record["slot_number"]
    calc["record"]         = record
    return calc


def confirm_exit(vehicle_number: str, exit_time_str: str) -> dict:
    """
    Confirm vehicle exit: update records and free the slot.

    Returns {"success": bool, "message": str, "charge": float | None}
    """
    vehicle_number = vehicle_number.strip().upper()

    calc = preview_exit(vehicle_number, exit_time_str)
    if calc.get("error"):
        return {"success": False, "message": calc["error"], "charge": None}

    record = calc["record"]

    # Update parking record
    db.close_parking_record(
        vehicle_number,
        exit_time_str,
        calc["duration_str"],
        calc["charge"],
    )

    # Free the slot
    db.set_slot_free(record["slot_number"])

    return {
        "success": True,
        "message": (
            f"✅ Vehicle {vehicle_number} exited. Slot {record['slot_number']} is now free. "
            f"Total charge: ₹{calc['charge']:.0f}"
        ),
        "charge": calc["charge"],
    }
