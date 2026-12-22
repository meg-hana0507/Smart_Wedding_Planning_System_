
import streamlit as st
import pandas as pd

from sqlalchemy import inspect

# =========================================================
# 1. AUTHENTICATION UI
# =========================================================

from modules.authentication.landing_page import render_landing_page
from modules.authentication.admin_login import render_admin_login
from modules.authentication.admin_signup import render_admin_signup
from modules.authentication.admin_page import render_admin_page
from modules.authentication.user_login import render_user_login
from modules.authentication.user_signup import render_user_signup


# =========================================================
# 2. COMMON UI
# =========================================================

from modules.ui.theme import apply_wedding_theme
from modules.ui.sidebar import render_sidebar
from modules.ui.dashboard import render_dashboard
from modules.ui.wedding_profile import render_wedding_profile


# =========================================================
# 3. DATABASE
# =========================================================

from database.initialize_db import engine
from database.database import SessionLocal
from database.models import WeddingProfile


# =========================================================
# 4. WEDDING MANAGEMENT MODULES
# =========================================================

from modules.venue_vendors import render_venue_vendors

from modules.events_tasks.event import render_event_management
from modules.events_tasks.task import render_task_management

from modules.expenses.budget_management import show_budget_management

from modules.attendees.guest import render_guest_management
from modules.attendees.invitation import render_invitation_management


# =========================================================
# 5. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Smart Wedding Planning System",
    page_icon="💍",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================================
# 6. APPLY WEDDING THEME
# =========================================================

apply_wedding_theme()


# =========================================================
# 7. SESSION STATE INITIALIZATION
# =========================================================

VALID_PAGES = {
    "landing",
    "admin_login",
    "admin_signup",
    "user_login",
    "user_signup",
    "admin_page",
    "admin_dashboard",
    "user_dashboard",
    "dashboard"
}

st.session_state.setdefault("page", "landing")
st.session_state.setdefault("selected_page", "Dashboard")

# Demo accounts for development.
st.session_state.setdefault("accounts", {})

st.session_state.accounts.setdefault(
    "admin@wedding.com",
    {
        "name": "Administrator",
        "email": "admin@wedding.com",
        "password": "Admin@12345",
        "role": "admin"
    }
)

st.session_state.accounts.setdefault(
    "user@wedding.com",
    {
        "name": "Wedding User",
        "email": "user@wedding.com",
        "password": "User@12345",
        "role": "user"
    }
)

st.session_state.setdefault("logged_in", False)
st.session_state.setdefault("user_role", None)
st.session_state.setdefault("user_id", None)
st.session_state.setdefault("user_email", None)
st.session_state.setdefault("user_name", None)


# =========================================================
# 8. BROWSER URL AND PAGE SYNCHRONIZATION
# =========================================================

# Read the page from the browser URL.
# This allows the app to restore a supported page when
# the browser navigates to a URL containing that page.

url_page = st.query_params.get("page")

if url_page in VALID_PAGES:

    if st.session_state.page != url_page:
        st.session_state.page = url_page

else:

    # Add the current application page to the URL.
    st.query_params["page"] = st.session_state.page


# =========================================================
# 9. LANDING PAGE
# =========================================================

if st.session_state.page == "landing":

    render_landing_page()
    st.stop()


# =========================================================
# 10. ADMIN LOGIN
# =========================================================

elif st.session_state.page == "admin_login":

    render_admin_login()
    st.stop()


# =========================================================
# 11. ADMIN SIGNUP
# =========================================================

elif st.session_state.page == "admin_signup":

    render_admin_signup()
    st.stop()


# =========================================================
# 12. USER LOGIN
# =========================================================

elif st.session_state.page == "user_login":

    render_user_login()
    st.stop()


# =========================================================
# 13. USER SIGNUP
# =========================================================

elif st.session_state.page == "user_signup":

    render_user_signup()
    st.stop()



# =========================================================
# 14. ADMIN PORTAL
# =========================================================

elif st.session_state.page == "admin_page":

    if (
        st.session_state.logged_in
        and st.session_state.user_role == "admin"
    ):
        render_admin_page()
    else:
        st.session_state.page = "admin_login"
        st.query_params["page"] = "admin_login"
        st.rerun()

    st.stop()


# =========================================================
# 15. USER DASHBOARD
# =========================================================

elif st.session_state.page == "user_dashboard":

    if (
        not st.session_state.logged_in
        or st.session_state.user_role != "user"
    ):
        st.session_state.page = "user_login"
        st.query_params["page"] = "user_login"
        st.rerun()

    # Keep the user inside the common application layout.
    st.session_state.setdefault("selected_page", "Dashboard")


# =========================================================
# 16. ADMIN DASHBOARD ROUTE
# =========================================================

elif st.session_state.page == "admin_dashboard":

    if (
        st.session_state.logged_in
        and st.session_state.user_role == "admin"
    ):
        st.session_state.page = "dashboard"
        st.query_params["page"] = "dashboard"
        st.rerun()

    else:
        st.session_state.page = "admin_login"
        st.query_params["page"] = "admin_login"
        st.rerun()


# =========================================================
# 17. PROTECT APPLICATION
# =========================================================

if (
    not st.session_state.logged_in
    or st.session_state.user_role not in ["admin", "user"]
):

    st.session_state.page = "landing"
    st.query_params["page"] = "landing"
    st.rerun()

# =========================================================
# 18. INTERACTIVE SIDEBAR
# =========================================================

selected_module = render_sidebar()


# =========================================================
# 19. WEDDING SELECTION
# =========================================================

wedding_id = None
user_id = None

if selected_module in [
    "Budget & Expenses",
    "Guests & Invitations",
    "Events & Tasks"
]:

    db = SessionLocal()

    try:
        current_role = st.session_state.get("user_role")
        current_user_id = st.session_state.get("user_id")

        if current_role == "user" and current_user_id:
            weddings = (
                db.query(WeddingProfile)
                .filter(WeddingProfile.user_id == current_user_id)
                .order_by(WeddingProfile.id)
                .all()
            )
        else:
            weddings = db.query(WeddingProfile).order_by(
                WeddingProfile.id
            ).all()

        if not weddings:

            st.warning("No wedding profile found for your account yet.")

            st.info(
                "Please open **Wedding Profile** in the sidebar to create "
                "your wedding profile first."
            )

            st.stop()

        wedding_options = {
            f"{w.id} - {w.bride_name} & {w.groom_name}": w.id
            for w in weddings
        }

        selected_wedding = st.sidebar.selectbox(
            "💍 Select Wedding",
            list(wedding_options.keys()),
            key="main_wedding_selection"
        )

        wedding_id = wedding_options[selected_wedding]

        selected_wedding_record = db.query(
            WeddingProfile
        ).filter(
            WeddingProfile.id == wedding_id
        ).first()

        if selected_wedding_record:
            user_id = selected_wedding_record.user_id

    finally:

        db.close()


# =========================================================
# 20. DASHBOARD
# =========================================================

if selected_module == "Dashboard":

    render_dashboard()


# =========================================================
# 21. WEDDING PROFILE
# =========================================================

elif selected_module == "Wedding Profile":

    render_wedding_profile()


# =========================================================
# 22. VENUE & VENDORS
# =========================================================

elif selected_module == "Venue & Vendors":

    render_venue_vendors()


# =========================================================
# 23. BUDGET & EXPENSES
# =========================================================

elif selected_module == "Budget & Expenses":

    if wedding_id is not None:

        show_budget_management(wedding_id)


# =========================================================
# 24. GUESTS & INVITATIONS
# =========================================================

elif selected_module == "Guests & Invitations":

    st.markdown("""
        <div class="module-hero">
            <div class="module-hero-label">CELEBRATE TOGETHER</div>
            <h1>Guests &amp; Invitations</h1>
            <p>Maintain your guest directory, dietary preferences, and real-time RSVP responses.</p>
        </div>
    """, unsafe_allow_html=True)

    if wedding_id is not None and user_id is not None:

        guest_tab, invitation_tab = st.tabs([
            "👥 Guest Management",
            "💌 Invitation Management"
        ])

        with guest_tab:

            render_guest_management(
                user_id,
                wedding_id
            )

        with invitation_tab:

            render_invitation_management(
                user_id,
                wedding_id
            )

    else:

        st.warning("Please select a valid wedding profile.")


# =========================================================
# 25. EVENTS & TASKS
# =========================================================

elif selected_module == "Events & Tasks":

    st.markdown("""
        <div class="module-hero">
            <div class="module-hero-label">TIMELINE &amp; CHECKLIST</div>
            <h1>Events &amp; Tasks Management</h1>
            <p>Schedule your wedding ceremonies and coordinate every preparation milestone.</p>
        </div>
    """, unsafe_allow_html=True)

    if wedding_id is not None and user_id is not None:

        event_tab, task_tab = st.tabs([
            "📅 Event Management",
            "✅ Task Management"
        ])

        with event_tab:

            render_event_management(
                user_id,
                wedding_id
            )

        with task_tab:

            render_task_management(
                user_id,
                wedding_id
            )

    else:

        st.warning("Please select a wedding profile.")


# =========================================================
# 26. DATABASE EXPLORER
# =========================================================

elif selected_module == "Database Explorer":

    st.markdown("""
        <div class="module-hero">
            <div class="module-hero-label">SYSTEM INSIGHTS &amp; DATA</div>
            <h1>Database Explorer</h1>
            <p>Explore live SQLite tables, inspect schemas, export CSVs, and view planning analytics.</p>
        </div>
    """, unsafe_allow_html=True)

    inspector = inspect(engine)

    table_list = inspector.get_table_names()

    if not table_list:

        st.warning("No database tables found.")

        st.stop()


    # -----------------------------------------------------
    # DATABASE COUNTS
    # -----------------------------------------------------

    def get_table_count(table_name):

        if table_name not in table_list:
            return 0

        with engine.connect() as conn:

            result = conn.exec_driver_sql(
                f'SELECT COUNT(*) FROM "{table_name}"'
            )

            return result.scalar() or 0


    total_users = get_table_count("users")
    total_venues = get_table_count("venues")
    total_vendors = get_table_count("vendors")
    total_guests = get_table_count("guests")
    total_tasks = get_table_count("tasks")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("👥 Users", total_users)
    col2.metric("🏛️ Venues", total_venues)
    col3.metric("🤝 Vendors", total_vendors)
    col4.metric("💌 Guests", total_guests)
    col5.metric("✅ Tasks", total_tasks)

    st.divider()


    # -----------------------------------------------------
    # TABLE SELECTION
    # -----------------------------------------------------

    st.subheader("📁 Explore Database Tables")

    default_index = (
        table_list.index("guests")
        if "guests" in table_list
        else 0
    )

    selected_table = st.selectbox(
        "Select Table",
        table_list,
        index=default_index
    )


    # -----------------------------------------------------
    # TABLE DATA
    # -----------------------------------------------------

    st.subheader(f"📋 {selected_table}")

    with engine.connect() as conn:

        df = pd.read_sql_query(
            f'SELECT * FROM "{selected_table}"',
            conn
        )

    search_query = st.text_input(
        "🔍 Search database records"
    )

    if search_query:

        mask = df.astype(str).apply(
            lambda row: row.str.contains(
                search_query,
                case=False,
                na=False
            ).any(),
            axis=1
        )

        filtered_df = df[mask]

        st.write(
            f"Found {len(filtered_df)} matching records."
        )

    else:

        filtered_df = df

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    st.caption(f"Total records: {len(df)}")


    # -----------------------------------------------------
    # DOWNLOAD CSV
    # -----------------------------------------------------

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download CSV",
        data=csv,
        file_name=f"{selected_table}.csv",
        mime="text/csv"
    )


    # -----------------------------------------------------
    # TABLE SCHEMA
    # -----------------------------------------------------

    with st.expander("ℹ️ View Table Schema"):

        with engine.connect() as conn:

            schema_df = pd.read_sql_query(
                f'PRAGMA table_info("{selected_table}")',
                conn
            )

        st.dataframe(
            schema_df,
            use_container_width=True
        )


    # -----------------------------------------------------
    # DATABASE INSIGHTS
    # -----------------------------------------------------

    st.divider()

    st.subheader("📊 Database Insights")

    chart_col1, chart_col2 = st.columns(2)


    # Guest RSVP Breakdown

    with chart_col1:

        st.write("##### 💌 Guest RSVP Breakdown")

        if "invitations" in table_list:

            with engine.connect() as conn:

                rsvp_df = pd.read_sql_query(
                    """
                    SELECT rsvp_status, COUNT(*) AS count
                    FROM invitations
                    GROUP BY rsvp_status
                    """,
                    conn
                )

            if not rsvp_df.empty:

                st.bar_chart(
                    rsvp_df.set_index("rsvp_status")
                )

            else:

                st.info("No RSVP data available.")

        else:

            st.info("Invitations table not found.")


    # Budget Allocation

    with chart_col2:

        st.write("##### 💰 Budget Allocation")

        if "budget_categories" in table_list:

            with engine.connect() as conn:

                budget_df = pd.read_sql_query(
                    """
                    SELECT category_name, allocated_amount
                    FROM budget_categories
                    LIMIT 6
                    """,
                    conn
                )

            if not budget_df.empty:

                st.bar_chart(
                    budget_df.set_index("category_name")
                )

            else:

                st.info("No budget data available.")

        else:

            st.info("Budget categories table not found.")
