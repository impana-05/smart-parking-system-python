"""
auth.py – PARKSMART Smart Parking Management System
Handles login validation and session-state management.
"""

import streamlit as st
from database import get_user

MAX_ATTEMPTS = 3


def init_session():
    """Initialise all required session-state keys to safe defaults."""
    defaults = {
        "logged_in":    False,
        "username":     None,
        "role":         None,
        "login_attempts": 0,
        "locked":       False,
        "current_page": "login",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def attempt_login(username: str, password: str) -> tuple[bool, str]:
    """
    Validate credentials and update session state.

    Returns (success: bool, message: str).
    """
    if st.session_state.get("locked"):
        return False, "🔒 Account locked after 3 failed attempts. Please restart the app."

    user = get_user(username)

    if user and user["password"] == password:
        # Successful login
        st.session_state.logged_in      = True
        st.session_state.username       = user["username"]
        st.session_state.role           = user["role"]
        st.session_state.login_attempts = 0
        st.session_state.locked         = False
        st.session_state.current_page   = "dashboard"
        return True, f"Welcome, {username}!"

    # Failed login
    st.session_state.login_attempts += 1
    remaining = MAX_ATTEMPTS - st.session_state.login_attempts

    if st.session_state.login_attempts >= MAX_ATTEMPTS:
        st.session_state.locked = True
        return False, "🔒 Too many failed attempts. Account locked. Restart the app to try again."

    return False, f"❌ Invalid username or password. {remaining} attempt(s) remaining."


def logout():
    """Clear all session state and redirect to the login page."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_session()


def require_login():
    """Call at the top of every protected page. Redirects if not logged in."""
    if not st.session_state.get("logged_in"):
        st.warning("⚠️ Please log in to access this page.")
        st.stop()


def require_role(role: str):
    """
    Ensure the logged-in user has the required role.
    Stops execution and shows an error if not.
    """
    require_login()
    if st.session_state.get("role") != role:
        st.error(f"🚫 Access denied. This page is restricted to {role}s only.")
        st.stop()
