
import streamlit as st

from database.connection import SessionLocal
from database.models import (
    User, WeddingProfile, Venue, Vendor,
    VendorBooking, VenueBooking, Guest, Event, Expense
)


def render_admin_dashboard(user):
    db = SessionLocal()

    try:
        st.markdown("""
            <div class="dashboard-hero">
                <div class="hero-label">VOSPHERE ADMINISTRATION</div>
                <h1>Platform Overview</h1>
                <p>Manage the VowSphere wedding planning platform.</p>
            </div>
        """, unsafe_allow_html=True)

        st.subheader(f"Welcome, {user['name']}!")

        stats = [
            ("Registered Accounts", db.query(User).count()),
            ("Wedding Profiles", db.query(WeddingProfile).count()),
            ("Venues", db.query(Venue).count()),
            ("Vendors", db.query(Vendor).count()),
            ("Booking Requests", db.query(VendorBooking).count() + db.query(VenueBooking).count()),
            ("Guests", db.query(Guest).count()),
            ("Events", db.query(Event).count()),
            ("Expenses", db.query(Expense).count()),
        ]

        st.markdown("### Platform Statistics")

        cols = st.columns(4)

        for index, (label, value) in enumerate(stats):
            with cols[index % 4]:
                st.metric(label, value)

        st.divider()

        st.markdown("### Registered Accounts")

        accounts = (
            db.query(User)
            .order_by(User.id.desc())
            .all()
        )

        account_data = [
            {
                "ID": account.id,
                "Name": account.name,
                "Email": account.email,
                "Role": account.role,
            }
            for account in accounts
        ]

        st.dataframe(
            account_data,
            use_container_width=True,
            hide_index=True,
        )

        st.caption("VowSphere | Administration Dashboard")

    finally:
        db.close()
