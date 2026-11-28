"""
app.py – PARKSMART Smart Parking Management System
Main Streamlit entry point.  All page renderers live here.
"""

import time
from datetime import datetime

import streamlit as st

# ── Local modules ────────────────────────────────────────────────────────────
import database as db
import auth
import parking as pk
import dashboard as dash

# ── App config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PARKSMART – Smart Parking",
    page_icon="🅿️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATETIME_FMT = "%Y-%m-%d %H:%M:%S"


# ═════════════════════════════════════════════════════════════════════════════
#  LOGIN PAGE
# ═════════════════════════════════════════════════════════════════════════════

def render_login():
    dash.inject_css()

    # ── Animated vehicle banner ──────────────────────────────────────────────
    vehicles = ["🚗", "🏍️", "🚙", "🛵", "🚕", "🏎️"]
    # Build a scrolling marquee using HTML (Streamlit markdown supports it)
    marquee_items = "  ".join(vehicles * 8)
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(90deg,#0f0c07,#1a1510,#0f0c07);
            border-radius: 14px;
            padding: 0.9rem 1rem;
            overflow: hidden;
            border: 1px solid #3d3010;
            margin-bottom: 1.5rem;
            font-size: 1.8rem;
            white-space: nowrap;
        ">
            <marquee behavior="scroll" direction="left" scrollamount="6">
                🛣️ &nbsp; {marquee_items} &nbsp; 🛣️
            </marquee>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Logo / title ─────────────────────────────────────────────────────────
    st.markdown(
        """
        <div style="text-align:center;margin-bottom:2rem;">
            <div style="font-size:4rem;">🅿️</div>
            <h1 style="
                background: linear-gradient(90deg,#c9a84c,#f5c518,#e8b84b);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                font-size: 2.8rem;
                font-weight: 900;
                margin: 0;
            ">PARKSMART</h1>
            <p style="color:#6b5a2a;font-size:1rem;margin-top:.3rem;">
                Smart Parking Management System
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Login card ───────────────────────────────────────────────────────────
    _, col, _ = st.columns([1, 1.6, 1])
    with col:
        st.markdown(
            """
            <div style="
                background: linear-gradient(135deg,#1a1408,#251d0d);
                border: 1px solid #5a4a1a;
                border-radius: 16px;
                padding: 2rem 2rem 1.5rem;
            ">
                <h3 style='text-align:center;color:#f5c518!important;margin-bottom:1.2rem;'>
                    🔐 Sign In
                </h3>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Show lock message if locked
        if st.session_state.get("locked"):
            st.error(
                "🔒 Account locked after 3 failed attempts. Restart the application to try again."
            )
            return

        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("👤 Username", placeholder="Enter username")
            password = st.text_input("🔑 Password", type="password", placeholder="Enter password")
            submitted = st.form_submit_button("🚀 Login", use_container_width=True)

        if submitted:
            if not username or not password:
                st.warning("⚠️ Please enter both username and password.")
            else:
                success, msg = auth.attempt_login(username, password)
                if success:
                    st.success(msg)
                    time.sleep(0.5)
                    st.rerun()
                else:
                    st.error(msg)

        st.markdown(
            """
            <div style="text-align:center;margin-top:1rem;color:#6b5a2a;font-size:.82rem;">
                Demo credentials → <b style="color:#f5c518">attendant / attendant123</b> &nbsp;|&nbsp;
                <b style="color:#f5c518">manager / manager123</b>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ═════════════════════════════════════════════════════════════════════════════
#  SIDEBAR NAVIGATION
# ═════════════════════════════════════════════════════════════════════════════

def render_sidebar():
    role = st.session_state.get("role", "")

    with st.sidebar:
        st.markdown(
            """
            <div style="text-align:center;padding:.5rem 0 1rem;">
                <span style="font-size:2.2rem;">🅿️</span>
                <h2 style="color:#f5c518!important;margin:0;font-size:1.3rem;">PARKSMART</h2>
                <p style="color:#6b5a2a;font-size:.78rem;margin:0;">Smart Parking System</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        # User info badge
        role_emoji = "👔" if role == "manager" else "👷"
        st.markdown(
            f"""
            <div style="
                background:#1a1408;border:1px solid #5a4a1a;
                border-radius:10px;padding:.6rem 1rem;margin-bottom:1rem;
            ">
                {role_emoji} <b style="color:#f5c518">{st.session_state.get("username","")}</b>
                <span style="color:#6b5a2a;font-size:.8rem;"> ({role.capitalize()})</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Navigation buttons
        if role == "attendant":
            nav_items = [
                ("🏠 Dashboard",       "att_dashboard"),
                ("🅿️ Parking Slots",   "slots"),
                ("🚗 Vehicle Entry",    "entry"),
                ("🚪 Vehicle Exit",     "exit"),
                ("📋 Parking History",  "history"),
            ]
        else:  # manager
            nav_items = [
                ("📊 Manager Dashboard",        "mgr_dashboard"),
                ("🅿️ Parking Slots",            "slots"),
                ("🚘 Current Parked Vehicles",  "current_vehicles"),
                ("📋 Parking History",          "history"),
            ]

        for label, page_key in nav_items:
            active = st.session_state.get("current_page") == page_key
            if st.button(
                label,
                key=f"nav_{page_key}",
                use_container_width=True,
                type="primary" if active else "secondary",
            ):
                st.session_state["current_page"] = page_key
                st.rerun()

        st.divider()
        if st.button("🔓 Logout", use_container_width=True, type="secondary"):
            auth.logout()
            st.rerun()


# ═════════════════════════════════════════════════════════════════════════════
#  ATTENDANT DASHBOARD
# ═════════════════════════════════════════════════════════════════════════════

def page_att_dashboard():
    auth.require_role("attendant")
    dash.page_header(
        "🏠 Attendant Dashboard",
        f"Welcome back, {st.session_state['username']}! Here's your parking overview.",
    )

    counts = db.get_slot_counts()
    dash.stat_cards(counts)
    st.divider()

    col_left, col_right = st.columns([1, 1])
    with col_left:
        st.subheader("📈 Slot Availability")
        dash.availability_bars(counts)
    with col_right:
        st.subheader("⏱️ Recent Vehicle Entries")
        dash.recent_entries_table(limit=5)

    st.divider()
    st.subheader("⚡ Quick Actions")
    q1, q2, q3 = st.columns(3)
    with q1:
        if st.button("🚗 Vehicle Entry", use_container_width=True, key="quick_entry"):
            st.session_state["current_page"] = "entry"
            st.rerun()
    with q2:
        if st.button("🚪 Vehicle Exit", use_container_width=True, key="quick_exit"):
            st.session_state["current_page"] = "exit"
            st.rerun()
    with q3:
        if st.button("🅿️ View Slots", use_container_width=True, key="quick_slots"):
            st.session_state["current_page"] = "slots"
            st.rerun()


# ═════════════════════════════════════════════════════════════════════════════
#  MANAGER DASHBOARD
# ═════════════════════════════════════════════════════════════════════════════

def page_mgr_dashboard():
    auth.require_role("manager")
    dash.page_header(
        "📊 Manager Dashboard",
        "Read-only view of all parking operations and statistics.",
    )

    counts = db.get_slot_counts()
    dash.stat_cards(counts)
    st.divider()

    col_left, col_right = st.columns([1, 1])
    with col_left:
        st.subheader("📈 Slot Availability")
        dash.availability_bars(counts)

    with col_right:
        total_rev = db.get_total_revenue()
        occupancy = (
            round(counts["occupied"] / counts["total"] * 100) if counts["total"] else 0
        )
        st.subheader("💰 Revenue & Stats")
        st.metric("Total Revenue Collected", f"₹ {total_rev:.0f}")
        st.metric("Parking Occupancy Rate", f"{occupancy}%")
        st.metric("Vehicles Currently Parked", counts["occupied"])

    st.divider()
    st.subheader("🚘 Currently Parked Vehicles")
    dash.active_vehicles_table()


# ═════════════════════════════════════════════════════════════════════════════
#  PARKING SLOTS PAGE
# ═════════════════════════════════════════════════════════════════════════════

def page_slots():
    auth.require_login()
    dash.page_header(
        "🅿️ Parking Slots",
        "Live status of all car and bike parking slots.",
    )

    counts = db.get_slot_counts()
    dash.stat_cards(counts)
    st.divider()

    tab_all, tab_cars, tab_bikes = st.tabs(["All Slots", "🚗 Car Slots", "🏍️ Bike Slots"])

    all_slots  = db.get_all_slots()
    car_slots  = [s for s in all_slots if s["vehicle_type"] == "Car"]
    bike_slots = [s for s in all_slots if s["vehicle_type"] == "Bike"]

    def render_slot_rows(slot_list):
        rows = []
        for s in slot_list:
            rows.append({
                "Slot No.":       s["slot_number"],
                "Vehicle Type":   s["vehicle_type"],
                "Status":         "🟢 Free" if s["status"] == "Free" else "🔴 Occupied",
                "Vehicle Number": s["vehicle_number"] or "—",
            })
        st.dataframe(rows, use_container_width=True, hide_index=True)

    with tab_all:
        render_slot_rows(all_slots)
    with tab_cars:
        render_slot_rows(car_slots)
    with tab_bikes:
        render_slot_rows(bike_slots)


# ═════════════════════════════════════════════════════════════════════════════
#  VEHICLE ENTRY PAGE  (Attendant only)
# ═════════════════════════════════════════════════════════════════════════════

def page_vehicle_entry():
    auth.require_role("attendant")
    dash.page_header(
        "🚗 Vehicle Entry",
        "Register a new vehicle and assign a parking slot.",
    )

    counts = db.get_slot_counts()
    c1, c2 = st.columns(2)
    with c1:
        st.metric("🚗 Car Slots Available",   counts["car_free"])
    with c2:
        st.metric("🏍️ Bike Slots Available",  counts["bike_free"])

    st.divider()

    with st.form("entry_form", clear_on_submit=True):
        st.subheader("📝 Vehicle Details")

        col_a, col_b = st.columns(2)
        with col_a:
            vehicle_number = st.text_input(
                "🚘 Vehicle Registration Number",
                placeholder="e.g. MH12AB1234",
            )
        with col_b:
            vehicle_type = st.selectbox("🔧 Vehicle Type", ["Car", "Bike"])

        entry_dt = datetime.now().strftime(DATETIME_FMT)
        st.info(f"⏰ Entry Time (auto-set): **{entry_dt}**")

        submitted = st.form_submit_button("🅿️ Park Vehicle", use_container_width=True)

    if submitted:
        result = pk.park_vehicle(vehicle_number, vehicle_type)
        if result["success"]:
            st.success(result["message"])
            st.balloons()
        else:
            st.error(result["message"])


# ═════════════════════════════════════════════════════════════════════════════
#  VEHICLE EXIT PAGE  (Attendant only)
# ═════════════════════════════════════════════════════════════════════════════

def page_vehicle_exit():
    auth.require_role("attendant")
    dash.page_header(
        "🚪 Vehicle Exit",
        "Process vehicle exit and calculate parking charges.",
    )

    # ── State flags for exit flow ────────────────────────────────────────────
    if "exit_preview" not in st.session_state:
        st.session_state["exit_preview"] = None
    if "exit_confirmed" not in st.session_state:
        st.session_state["exit_confirmed"] = False

    # ── Step 1: Lookup + preview ─────────────────────────────────────────────
    with st.form("exit_form"):
        st.subheader("🔍 Vehicle Lookup")

        col_a, col_b = st.columns(2)
        with col_a:
            vehicle_number = st.text_input(
                "🚘 Vehicle Registration Number",
                placeholder="e.g. MH12AB1234",
            )
        with col_b:
            default_exit = datetime.now().strftime(DATETIME_FMT)
            exit_time_str = st.text_input(
                "⏰ Exit Date & Time (YYYY-MM-DD HH:MM:SS)",
                value=default_exit,
            )

        calc_btn = st.form_submit_button("💰 Calculate Charges", use_container_width=True)

    if calc_btn:
        st.session_state["exit_confirmed"] = False
        if not vehicle_number.strip():
            st.error("❌ Please enter a vehicle registration number.")
        else:
            preview = pk.preview_exit(vehicle_number, exit_time_str)
            st.session_state["exit_preview"] = preview

    # ── Step 2: Show preview card ─────────────────────────────────────────────
    preview = st.session_state.get("exit_preview")

    if preview:
        if preview.get("error"):
            st.error(f"❌ {preview['error']}")
            st.session_state["exit_preview"] = None
        elif not st.session_state.get("exit_confirmed"):
            st.divider()
            st.subheader("📋 Parking Charge Summary")

            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.metric("Vehicle", preview.get("vehicle_number", "—"))
            with c2:
                st.metric("Slot",    preview.get("slot_number", "—"))
            with c3:
                st.metric("Duration", preview.get("duration_str", "—"))
            with c4:
                st.metric("💰 Charge", f"₹ {preview['charge']:.0f}")

            st.info(
                f"📌 **Entry:** {preview['entry_time']}  "
                f"→  **Exit:** {preview['exit_time']}  "
                f"→  **Hours billed:** {preview['total_hours']}"
            )

            col_yes, col_no = st.columns(2)
            with col_yes:
                if st.button("✅ Confirm Exit", use_container_width=True, type="primary"):
                    result = pk.confirm_exit(
                        preview["vehicle_number"], preview["exit_time"]
                    )
                    if result["success"]:
                        st.session_state["exit_confirmed"] = True
                        st.session_state["exit_preview"]   = None
                        st.success(result["message"])
                        st.balloons()
                    else:
                        st.error(result["message"])
            with col_no:
                if st.button("❌ Cancel", use_container_width=True):
                    st.session_state["exit_preview"]   = None
                    st.session_state["exit_confirmed"] = False
                    st.rerun()


# ═════════════════════════════════════════════════════════════════════════════
#  CURRENT PARKED VEHICLES PAGE  (Manager view)
# ═════════════════════════════════════════════════════════════════════════════

def page_current_vehicles():
    auth.require_role("manager")
    dash.page_header(
        "🚘 Current Parked Vehicles",
        "Read-only view of all vehicles currently in the facility.",
    )
    counts = db.get_slot_counts()
    dash.stat_cards(counts)
    st.divider()
    dash.active_vehicles_table()


# ═════════════════════════════════════════════════════════════════════════════
#  PARKING HISTORY PAGE
# ═════════════════════════════════════════════════════════════════════════════

def page_parking_history():
    auth.require_login()
    dash.page_header(
        "📋 Parking History",
        "Complete log of all completed parking transactions.",
    )
    dash.history_table()


# ═════════════════════════════════════════════════════════════════════════════
#  ROUTER
# ═════════════════════════════════════════════════════════════════════════════

# Map of valid page keys and the roles that may access them
ATTENDANT_PAGES = {"att_dashboard", "slots", "entry", "exit", "history"}
MANAGER_PAGES   = {"mgr_dashboard", "slots", "current_vehicles", "history"}

PAGE_MAP = {
    "att_dashboard":    page_att_dashboard,
    "mgr_dashboard":    page_mgr_dashboard,
    "slots":            page_slots,
    "entry":            page_vehicle_entry,
    "exit":             page_vehicle_exit,
    "current_vehicles": page_current_vehicles,
    "history":          page_parking_history,
}


def route():
    """Decide which page to render based on session state."""
    auth.init_session()
    db.init_db()

    if not st.session_state.get("logged_in"):
        render_login()
        return

    role         = st.session_state.get("role", "")
    current_page = st.session_state.get("current_page", "")

    # Enforce role-based page access
    if role == "attendant" and current_page not in ATTENDANT_PAGES:
        st.session_state["current_page"] = "att_dashboard"
        current_page = "att_dashboard"
    elif role == "manager" and current_page not in MANAGER_PAGES:
        st.session_state["current_page"] = "mgr_dashboard"
        current_page = "mgr_dashboard"

    render_sidebar()

    page_fn = PAGE_MAP.get(current_page)
    if page_fn:
        page_fn()
    else:
        st.error("Page not found.")


# ═════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    route()
else:
    # Streamlit runs the module on every interaction; support both modes
    route()
