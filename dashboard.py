"""
dashboard.py – PARKSMART Smart Parking Management System
Reusable UI components: stat cards, slot table, history table, etc.
"""

import streamlit as st
import database as db


# ─── Shared CSS injected once per session ────────────────────────────────────

GLOBAL_CSS = """
<style>
/* ── Page & sidebar background ───────────────────────────────────────── */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0a0804 0%, #110e08 50%, #0a0804 100%);
    color: #e8dfc8;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f0c07 0%, #1a1510 100%);
    border-right: 1px solid #3d3010;
}
[data-testid="stSidebar"] * { color: #d4b896 !important; }
[data-testid="stSidebarContent"] h1,
[data-testid="stSidebarContent"] h2,
[data-testid="stSidebarContent"] h3 { color: #f5c518 !important; }

/* ── Metric / stat cards ──────────────────────────────────────────────── */
[data-testid="metric-container"] {
    background: linear-gradient(135deg, #1a1408 0%, #251d0d 100%);
    border: 1px solid #5a4a1a;
    border-radius: 12px;
    padding: 1rem 1.2rem;
}
[data-testid="stMetricLabel"]  { color: #9e8a60 !important; font-size: 0.85rem; }
[data-testid="stMetricValue"]  { color: #f5c518 !important; font-size: 2rem; font-weight: 700; }

/* ── Buttons ──────────────────────────────────────────────────────────── */
.stButton > button {
    background: linear-gradient(90deg, #c9a84c 0%, #f5c518 100%);
    color: #0a0804;
    border: none;
    border-radius: 8px;
    font-weight: 700;
    padding: 0.5rem 1.5rem;
    transition: transform .15s, box-shadow .15s;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 24px rgba(245,197,24,.35);
}

/* ── Inputs & selects ─────────────────────────────────────────────────── */
.stTextInput input, .stSelectbox select, .stDateInput input {
    background: #1a1408 !important;
    color: #e8dfc8 !important;
    border: 1px solid #5a4a1a !important;
    border-radius: 8px !important;
}

/* ── Dataframe / tables ───────────────────────────────────────────────── */
[data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }

/* ── Success / error / warning banners ───────────────────────────────── */
.stSuccess { background: #052e16 !important; border-left: 4px solid #22c55e !important; }
.stError   { background: #450a0a !important; border-left: 4px solid #ef4444 !important; }
.stWarning { background: #2e1f04 !important; border-left: 4px solid #f5c518 !important; }
.stInfo    { background: #1a1408 !important; border-left: 4px solid #c9a84c !important; }

/* ── Section headers ─────────────────────────────────────────────────── */
h1, h2, h3 { color: #f5c518 !important; }
p, li, label { color: #d4b896; }

/* ── Divider ──────────────────────────────────────────────────────────── */
hr { border-color: #3d3010; }
</style>
"""


def inject_css():
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


# ─── Page header banner ───────────────────────────────────────────────────────

def page_header(title: str, subtitle: str = ""):
    inject_css()
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(90deg,#1a1408,#2a2010,#1a1408);
            border-radius: 14px;
            padding: 1.4rem 2rem;
            margin-bottom: 1.5rem;
            border: 1px solid #5a4a1a;
            border-left: 4px solid #f5c518;
        ">
            <h1 style="margin:0;font-size:1.8rem;color:#f5c518!important;">{title}</h1>
            {"<p style='margin:0.3rem 0 0;color:#9e8a60;font-size:0.95rem;'>" + subtitle + "</p>" if subtitle else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )


# ─── Stat cards row ───────────────────────────────────────────────────────────

def stat_cards(counts: dict):
    """Display four metric cards using st.metric."""
    c1, c2, c3, c4 = st.columns(4)
    occupancy = (
        round(counts["occupied"] / counts["total"] * 100) if counts["total"] else 0
    )
    with c1:
        st.metric("🅿️ Total Slots",    counts["total"])
    with c2:
        st.metric("🟢 Free Slots",      counts["free"])
    with c3:
        st.metric("🔴 Occupied Slots",  counts["occupied"])
    with c4:
        st.metric("📊 Occupancy",       f"{occupancy}%")


# ─── Slot status table ────────────────────────────────────────────────────────

def slot_table():
    """Render the parking slot status table with colored badges."""
    slots = db.get_all_slots()
    if not slots:
        st.info("No parking slots found in database.")
        return

    rows = []
    for s in slots:
        status_badge = (
            "🟢 Free" if s["status"] == "Free" else "🔴 Occupied"
        )
        rows.append(
            {
                "Slot No.":       s["slot_number"],
                "Vehicle Type":   s["vehicle_type"],
                "Status":         status_badge,
                "Vehicle Number": s["vehicle_number"] or "—",
            }
        )

    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True,
    )


# ─── Active vehicles table ────────────────────────────────────────────────────

def active_vehicles_table():
    """Render table of all currently parked vehicles."""
    records = db.get_all_active_records()
    if not records:
        st.info("No vehicles currently parked.")
        return

    rows = [
        {
            "Vehicle Number": r["vehicle_number"],
            "Vehicle Type":   r["vehicle_type"],
            "Slot Number":    r["slot_number"],
            "Entry Time":     r["entry_time"],
        }
        for r in records
    ]
    st.dataframe(rows, use_container_width=True, hide_index=True)


# ─── Parking history table ────────────────────────────────────────────────────

def history_table():
    """Render the completed parking transactions."""
    history = db.get_parking_history()
    if not history:
        st.info("No parking history yet.")
        return

    rows = [
        {
            "Vehicle No.":    r["vehicle_number"],
            "Type":           r["vehicle_type"],
            "Slot":           r["slot_number"],
            "Entry Time":     r["entry_time"],
            "Exit Time":      r["exit_time"],
            "Duration":       r["duration"],
            "Charge (₹)":    f"₹ {r['charge']:.0f}" if r["charge"] is not None else "—",
        }
        for r in history
    ]
    st.dataframe(rows, use_container_width=True, hide_index=True)

    # Revenue summary
    total_rev = db.get_total_revenue()
    st.markdown(
        f"""
        <div style="text-align:right;margin-top:.5rem;font-size:1.05rem;color:#f5c518;font-weight:700;">
            💰 Total Revenue Collected: ₹ {total_rev:.0f}
        </div>
        """,
        unsafe_allow_html=True,
    )


# ─── Recent entries mini-table ────────────────────────────────────────────────

def recent_entries_table(limit: int = 5):
    entries = db.get_recent_entries(limit)
    if not entries:
        st.info("No recent entries.")
        return
    rows = [
        {
            "Vehicle No.": r["vehicle_number"],
            "Type":        r["vehicle_type"],
            "Slot":        r["slot_number"],
            "Entry Time":  r["entry_time"],
        }
        for r in entries
    ]
    st.dataframe(rows, use_container_width=True, hide_index=True)


# ─── Availability bars ────────────────────────────────────────────────────────

def availability_bars(counts: dict):
    """Show progress bars for car and bike slot availability."""
    car_total  = counts["car_free"] + counts["car_occupied"]
    bike_total = counts["bike_free"] + counts["bike_occupied"]

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**🚗 Car Slots**")
        car_pct = counts["car_free"] / car_total if car_total else 0
        st.progress(car_pct)
        st.caption(f"{counts['car_free']} free / {car_total} total")
    with col2:
        st.markdown("**🏍️ Bike Slots**")
        bike_pct = counts["bike_free"] / bike_total if bike_total else 0
        st.progress(bike_pct)
        st.caption(f"{counts['bike_free']} free / {bike_total} total")
