

import streamlit as st

from database.connection import SessionLocal
from database.models import (
    Venue, Vendor, Guest, Event, Expense, WeddingProfile
)


def render_dashboard(user):
    db = SessionLocal()

    try:
        profile = (
            db.query(WeddingProfile)
            .filter(WeddingProfile.user_id == user["id"])
            .first()
        )

        # ---------------- PAGE HEADER ----------------

        st.markdown("""
            <div class="dashboard-hero">
                <div class="hero-label">YOUR SPECIAL JOURNEY</div>
                <h1>Your wedding, beautifully organized.</h1>
                <p>Every little detail brings you closer to your perfect day.</p>
            </div>
        """, unsafe_allow_html=True)

        st.markdown(
            f"<p class='welcome-line'>Welcome back, "
            f"<strong>{user['name']}</strong> 🌷</p>",
            unsafe_allow_html=True
        )

        if profile:
            bride = profile.bride_name or "Bride"
            groom = profile.groom_name or "Groom"
            location = profile.location or "Location not added"

            st.markdown(f"""
                <div class="couple-card">
                    <div class="couple-small">CELEBRATING LOVE</div>
                    <div class="couple-names">{bride} & {groom}</div>
                    <div class="couple-location">♡ &nbsp; {location}</div>
                </div>
            """, unsafe_allow_html=True)

            wedding_id = profile.id

            guest_count = db.query(Guest).filter(
                Guest.wedding_id == wedding_id
            ).count()

            event_count = db.query(Event).filter(
                Event.wedding_id == wedding_id
            ).count()

            expense_total = sum(
                row[0] or 0
                for row in db.query(Expense.amount).filter(
                    Expense.wedding_id == wedding_id
                ).all()
            )

            budget = profile.total_budget or 0

        else:
            guest_count = 0
            event_count = 0
            expense_total = 0
            budget = 0

            st.info(
                "Your wedding profile is not set up yet. "
                "Create your profile to start planning your celebration."
            )

        venue_count = db.query(Venue).count()
        vendor_count = db.query(Vendor).count()

        # ---------------- STATISTICS ----------------

        st.markdown(
            "<div class='section-heading'>Your planning at a glance</div>",
            unsafe_allow_html=True
        )

        metrics = [
            ("♧", "Guests", guest_count, "People on your list"),
            ("♡", "Events", event_count, "Planned celebrations"),
            ("⌂", "Venues", venue_count, "Available venues"),
            ("✧", "Vendors", vendor_count, "Available vendors"),
        ]

        cols = st.columns(4)

        for col, (symbol, label, value, description) in zip(cols, metrics):
            with col:
                st.markdown(f"""
                    <div class="dashboard-metric">
                        <div class="metric-symbol">{symbol}</div>
                        <div class="metric-label">{label}</div>
                        <div class="metric-number">{value}</div>
                        <div class="metric-description">{description}</div>
                    </div>
                """, unsafe_allow_html=True)

        # ---------------- BUDGET OVERVIEW ----------------

        st.markdown(
            "<div class='section-heading'>Your budget overview</div>",
            unsafe_allow_html=True
        )

        budget_col1, budget_col2 = st.columns([1.5, 1])

        with budget_col1:
            if profile and budget > 0:
                remaining = budget - expense_total
                progress = min(max(expense_total / budget, 0), 1)

                st.markdown(f"""
                    <div class="budget-card">
                        <div class="budget-label">TOTAL WEDDING BUDGET</div>
                        <div class="budget-amount">₹{budget:,.0f}</div>
                        <div class="budget-divider"></div>
                        <div class="budget-details">
                            <div>
                                <span>Amount spent</span>
                                <strong>₹{expense_total:,.0f}</strong>
                            </div>
                            <div>
                                <span>Remaining</span>
                                <strong>₹{remaining:,.0f}</strong>
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)

                st.markdown(
                    f"<p class='progress-caption'>Budget used: "
                    f"<strong>{progress * 100:.1f}%</strong></p>",
                    unsafe_allow_html=True
                )
                st.progress(progress)

            elif profile:
                st.markdown("""
                    <div class="budget-card">
                        <div class="budget-label">BUDGET TRACKER</div>
                        <div class="budget-empty">
                            Your budget has not been added yet.
                        </div>
                        <p>Add a budget in your Wedding Profile to track expenses.</p>
                    </div>
                """, unsafe_allow_html=True)

            else:
                st.markdown("""
                    <div class="budget-card">
                        <div class="budget-label">BUDGET TRACKER</div>
                        <div class="budget-empty">
                            Your planning journey starts here.
                        </div>
                        <p>Create your wedding profile to see your budget overview.</p>
                    </div>
                """, unsafe_allow_html=True)

        with budget_col2:
            st.markdown("""
                <div class="reminder-card">
                    <div class="reminder-icon">♡</div>
                    <div class="reminder-title">A little reminder</div>
                    <p>
                        You don't have to plan everything in one day.
                        Take one step at a time and enjoy every little moment.
                    </p>
                    <div class="reminder-footer">MADE WITH LOVE</div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown("""
            <div class="dashboard-footer">
                Made for your beautiful beginning ♡
            </div>
        """, unsafe_allow_html=True)

    finally:
        db.close()
