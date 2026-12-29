import streamlit as st
from html import escape
from datetime import date

from database.database import SessionLocal
from database.models import (
    WeddingProfile,
    Venue,
    Vendor,
    Guest,
    Event,
    Expense,
    Task,
)


def navigate_to_module(module_name):
    st.session_state.selected_page = module_name
    st.query_params["page"] = "dashboard"
    st.query_params["module"] = module_name
    st.rerun()


def render_dashboard():
    """Render the VowSphere-styled wedding dashboard connected to live SQLite data."""
    user_name = st.session_state.get("user_name") or "Wedding Planner"
    user_role = st.session_state.get("user_role") or "user"
    current_user_id = st.session_state.get("user_id")

    db = SessionLocal()
    try:
        profile = None
        if user_role == "user" and current_user_id:
            profile = (
                db.query(WeddingProfile)
                .filter(WeddingProfile.user_id == current_user_id)
                .first()
            )
        if profile is None and user_role == "admin":
            profile = db.query(WeddingProfile).order_by(WeddingProfile.id).first()

        # =====================================================
        # 1. EDITORIAL HERO HEADER
        # =====================================================
        st.markdown("""
            <div class="dashboard-hero">
                <div class="hero-label">YOUR SPECIAL JOURNEY</div>
                <h1>Your wedding, beautifully organized.</h1>
                <p>Every little detail brings you closer to your perfect day.</p>
            </div>
        """, unsafe_allow_html=True)

        st.markdown(
            f"<p class='welcome-line'>Welcome back, <strong>{escape(user_name)}</strong> 🌷</p>",
            unsafe_allow_html=True,
        )

        # =====================================================
        # 2. COUPLE CARD & LIVE COUNTS
        # =====================================================
        if profile:
            bride = escape(profile.bride_name or "Bride")
            groom = escape(profile.groom_name or "Groom")
            location = escape(profile.location or "Location not added")
            date_text = (
                profile.wedding_date.strftime("%d %B %Y")
                if profile.wedding_date
                else "Date not set"
            )

            st.markdown(f"""
                <div class="couple-card">
                    <div class="couple-small">CELEBRATING LOVE</div>
                    <div class="couple-names">{bride} &amp; {groom}</div>
                    <div class="couple-location">♡ &nbsp; {location} &nbsp;•&nbsp; 📅 {date_text}</div>
                </div>
            """, unsafe_allow_html=True)

            wedding_id = profile.id
            guest_count = db.query(Guest).filter(Guest.wedding_id == wedding_id).count()
            event_count = db.query(Event).filter(Event.wedding_id == wedding_id).count()
            task_count = db.query(Task).filter(Task.wedding_id == wedding_id).count()
            expense_total = sum(
                row[0] or 0
                for row in db.query(Expense.amount).filter(Expense.wedding_id == wedding_id).all()
            )
            budget = profile.total_budget or 0
            upcoming_events = (
                db.query(Event)
                .filter(Event.wedding_id == wedding_id, Event.event_date >= date.today())
                .order_by(Event.event_date, Event.start_time)
                .limit(5)
                .all()
            )
        else:
            guest_count = 0
            event_count = 0
            task_count = 0
            expense_total = 0
            budget = 0
            upcoming_events = []
            st.info(
                "Your wedding profile is not set up yet. "
                "Open **Wedding Profile** in the sidebar to add your details."
            )

        venue_count = db.query(Venue).count()
        vendor_count = db.query(Vendor).count()

        # =====================================================
        # 3. PLANNING METRICS AT A GLANCE
        # =====================================================
        st.markdown(
            "<div class='section-heading'>Your planning at a glance</div>",
            unsafe_allow_html=True,
        )

        metrics = [
            ("♧", "Guests", guest_count, "People on your list"),
            ("♡", "Events", event_count, "Planned celebrations"),
            ("✓", "Tasks", task_count, "Preparation checklist"),
            ("⌂", "Venues", venue_count, f"{vendor_count} vendors available"),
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

        # =====================================================
        # 4. BUDGET OVERVIEW & REMINDER CARD
        # =====================================================
        st.markdown(
            "<div class='section-heading'>Your budget overview</div>",
            unsafe_allow_html=True,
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
                    f"<p class='progress-caption'>Budget used: <strong>{progress * 100:.1f}%</strong></p>",
                    unsafe_allow_html=True,
                )
                st.progress(progress)

            elif profile:
                st.markdown("""
                    <div class="budget-card">
                        <div class="budget-label">BUDGET TRACKER</div>
                        <div class="budget-empty">Your budget has not been added yet.</div>
                        <p>Add a budget in your Wedding Profile to track expenses.</p>
                    </div>
                """, unsafe_allow_html=True)

            else:
                st.markdown("""
                    <div class="budget-card">
                        <div class="budget-label">BUDGET TRACKER</div>
                        <div class="budget-empty">Your planning journey starts here.</div>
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

        # =====================================================
        # 5. UPCOMING EVENTS PREVIEW
        # =====================================================
        st.markdown(
            "<div class='section-heading'>Upcoming wedding events</div>",
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            if upcoming_events:
                for ev in upcoming_events:
                    c1, c2, c3 = st.columns([2, 3, 2])
                    c1.write(f"📅 {ev.event_date.strftime('%d %B %Y')}")
                    c2.write(f"**{ev.event_name}**")
                    time_str = ev.start_time.strftime("%I:%M %p") if ev.start_time else "Time TBD"
                    loc_str = f" · {ev.location}" if ev.location else ""
                    c3.write(f"{time_str}{loc_str}")
            else:
                st.info("No upcoming events scheduled yet. Open **Events & Tasks** to add ceremonies.")

        # =====================================================
        # 6. QUICK MODULE NAVIGATION
        # =====================================================
        st.markdown(
            "<div class='section-heading'>Explore your wedding modules</div>",
            unsafe_allow_html=True,
        )

        modules = [
            ("👰", "Wedding Profile", "Manage couple details & AI assistant"),
            ("🏛️", "Venue & Vendors", "Browse venues, vendors & bookings"),
            ("💰", "Budget & Expenses", "Track allocations & spending"),
            ("👥", "Guests & Invitations", "Manage guest lists & RSVPs"),
            ("📅", "Events & Tasks", "Schedule functions & checklist"),
            ("🗄️", "Database Explorer", "Inspect live SQLite tables & charts"),
        ]

        mod_cols = st.columns(3)
        for index, (icon, title, description) in enumerate(modules):
            with mod_cols[index % 3]:
                st.markdown(f"""
                    <div class="feature-card" style="margin-bottom:0.65rem;">
                        <div class="feature-icon">{icon}</div>
                        <div class="feature-title">{title}</div>
                        <div class="feature-description">{description}</div>
                    </div>
                """, unsafe_allow_html=True)
                if st.button(f"Open {title}", key=f"module_{index}", use_container_width=True):
                    navigate_to_module(title)

        st.markdown("""
            <div class="dashboard-footer">
                Made for your beautiful beginning ♡
            </div>
        """, unsafe_allow_html=True)

    finally:
        db.close()
