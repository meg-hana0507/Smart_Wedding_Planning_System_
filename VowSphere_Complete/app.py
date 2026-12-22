
import streamlit as st
from pathlib import Path

from database.initialize_db import init_db

from modules.authentication import (
    init_session_state,
    render_login_page,
    logout_user,
)

from modules.dashboard import render_dashboard
from modules.admin_dashboard import render_admin_dashboard
from modules.admin_vendors import render_admin_vendors
from modules.venues.venues import render_venues_module
from modules.venue_booking import render_venue_booking
from modules.admin_venue_bookings import render_admin_venue_bookings

from modules.wedding_profile_page import render_wedding_profile
from modules.guest_management import render_guest_management
from modules.events.events import render_events_module
from modules.tasks.tasks import render_tasks_module
from modules.Expenses.expenses import render_expenses_module

# Groq AI Chatbot
from modules.chatbot.chatbot import render_vowsphere_chatbot


BASE_DIR = Path(__file__).resolve().parent


# =========================================================
# LOAD CSS
# =========================================================

def load_css():

    css_path = BASE_DIR / "styles" / "style.css"

    if css_path.exists():
        st.markdown(
            f"<style>{css_path.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )


# =========================================================
# ADMIN PORTAL
# =========================================================

def render_admin_portal(user):

    with st.sidebar:

        st.markdown("# VowSphere")
        st.caption("THE WEDDING EDIT · ADMINISTRATION")
        st.divider()

        st.write(f"Welcome, **{user['name']}**")

        page = st.radio(
            "ADMINISTRATION",
            [
                "Dashboard",
                "Venue Management",
                "Venue Booking Requests",
                "Vendor Management",
            ],
            key="admin_navigation",
        )

        st.divider()

        if st.button(
            "Log out",
            use_container_width=True,
            key="admin_logout",
        ):
            logout_user()
            st.rerun()

    if page == "Dashboard":

        render_admin_dashboard(user)

    elif page == "Venue Management":

        render_venues_module()

    elif page == "Venue Booking Requests":

        render_admin_venue_bookings()

    elif page == "Vendor Management":

        render_admin_vendors()


# =========================================================
# COUPLE PORTAL
# =========================================================

def render_couple_portal(user):

    with st.sidebar:

        st.markdown("# VowSphere")
        st.caption("THE WEDDING EDIT · YOUR CELEBRATION")
        st.divider()

        st.write(f"Welcome, **{user['name']}**")

        page = st.radio(
            "YOUR PLANNING",
            [
                "Dashboard",
                "Wedding Profile",
                "Find & Book Venues",
                "Guest Management",
                "Event Management",
                "Task Management",
                "Expense Management",
            ],
            key="couple_navigation",
        )

        st.divider()

        if st.button(
            "Log out",
            use_container_width=True,
            key="couple_logout",
        ):
            logout_user()
            st.rerun()

    if page == "Dashboard":

        render_dashboard(user)

    elif page == "Wedding Profile":

        render_wedding_profile(user)

    elif page == "Find & Book Venues":

        render_venue_booking(user)

    elif page == "Guest Management":

        render_guest_management(user)

    elif page == "Event Management":

        render_events_module(user)

    elif page == "Task Management":

        render_tasks_module(user)

    elif page == "Expense Management":

        render_expenses_module(user)


# =========================================================
# MAIN APPLICATION
# =========================================================

def main():

    st.set_page_config(
        page_title="VowSphere | Wedding Planning",
        page_icon="💍",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Load application styling
    load_css()

    # Initialize database and session
    init_db()
    init_session_state()

    # -----------------------------------------------------
    # LOGIN PAGE
    # -----------------------------------------------------

    if not st.session_state.get("logged_in", False):

        render_login_page()
        return

    # -----------------------------------------------------
    # GET LOGGED-IN USER
    # -----------------------------------------------------

    user = st.session_state.get("user")

    if not user or user.get("role") not in ("admin", "couple"):

        st.error(
            "Your account role could not be verified. "
            "Please sign in again."
        )

        logout_user()
        st.rerun()
        return

    # -----------------------------------------------------
    # ADMIN PORTAL
    # -----------------------------------------------------

    if user["role"] == "admin":

        render_admin_portal(user)

    # -----------------------------------------------------
    # COUPLE PORTAL
    # -----------------------------------------------------

    elif user["role"] == "couple":

        render_couple_portal(user)

    # -----------------------------------------------------
    # VOWSPHERE AI FLOATING CHATBOT
    # Available to both Admin and Couples
    # -----------------------------------------------------

    render_vowsphere_chatbot(user)


# =========================================================
# APPLICATION ENTRY POINT
# =========================================================

if __name__ == "__main__":
    main()
