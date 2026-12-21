
import streamlit as st
from textwrap import dedent


def render_html(content):
    st.html(dedent(content))


def navigate_to_module(module_name):

    st.session_state.selected_page = module_name

    st.query_params["page"] = "dashboard"
    st.query_params["module"] = module_name

    st.rerun()


def render_dashboard():

    # =====================================================
    # HEADER
    # =====================================================

    render_html("""
    <div style="padding:20px 0;">

        <p style="
            color:#ead2a8;
            font-size:12px;
            letter-spacing:4px;
            margin-bottom:10px;">
            SMART WEDDING PLANNING SYSTEM
        </p>

        <h1 style="
            color:#fff8ec;
            font-family:Georgia,serif;
            font-size:40px;
            margin:0;">
            Your Dream Wedding Starts Here ✨
        </h1>

        <p style="
            color:#f4e7d4;
            font-size:15px;
            margin-top:12px;">
            Plan every beautiful detail of your special day.
        </p>

    </div>
    """)

    # =====================================================
    # WELCOME CARD
    # =====================================================

    render_html("""
    <div style="
        background:rgba(255,250,242,0.97);
        padding:25px;
        border-radius:16px;
        border:1px solid #d8c19e;
        margin-bottom:20px;">

        <h2 style="
            color:#72513c;
            margin:0 0 10px 0;
            font-size:22px;">
            💍 Welcome to Your Wedding Dashboard
        </h2>

        <p style="
            color:#6e6258;
            font-size:14px;
            line-height:1.7;
            margin:0;">
            Manage your wedding profile, venues, vendors,
            expenses, guests, invitations and events
            from one place.
        </p>

    </div>
    """)

    # =====================================================
    # OVERVIEW
    # =====================================================

    render_html("""
    <h2 style="
        color:#fff8ec;
        font-family:Georgia,serif;
        margin:15px 0;">
        Wedding Overview
    </h2>
    """)

    # These are currently sample values.
    # Connect them to database queries when implementing
    # live dashboard statistics.

    metrics = [
        ("👥", "Total Guests", "250"),
        ("🏛️", "Venues Booked", "2"),
        ("💰", "Total Budget", "₹10,00,000"),
        ("📅", "Upcoming Events", "4")
    ]

    columns = st.columns(4)

    for col, (icon, label, value) in zip(columns, metrics):

        with col:

            render_html(f"""
            <div style="
                background:rgba(255,250,242,0.97);
                border:1px solid #d8c19e;
                border-radius:14px;
                padding:18px 8px;
                text-align:center;
                min-height:120px;">

                <div style="font-size:28px;">
                    {icon}
                </div>

                <p style="
                    color:#79695d;
                    font-size:12px;
                    margin:8px 0;">
                    {label}
                </p>

                <h2 style="
                    color:#5c4034;
                    font-size:20px;
                    margin:0;">
                    {value}
                </h2>

            </div>
            """)

    st.write("")

    # =====================================================
    # MODULES
    # =====================================================

    render_html("""
    <h2 style="
        color:#fff8ec;
        font-family:Georgia,serif;
        margin:15px 0;">
        Explore Your Wedding Modules
    </h2>
    """)

    modules = [
        (
            "👰",
            "Wedding Profile",
            "Manage wedding information"
        ),
        (
            "🏛️",
            "Venue & Vendors",
            "Manage bookings and vendors"
        ),
        (
            "💰",
            "Budget & Expenses",
            "Track spending and payments"
        ),
        (
            "👥",
            "Guests & Invitations",
            "Manage guests and RSVPs"
        ),
        (
            "📅",
            "Events & Tasks",
            "Plan schedules and activities"
        )
    ]

    columns = st.columns(3)

    for index, (icon, title, description) in enumerate(modules):

        with columns[index % 3]:

            with st.container(border=True):

                render_html(f"""
                <div style="
                    text-align:center;
                    padding:10px;">

                    <div style="font-size:30px;">
                        {icon}
                    </div>

                    <h3 style="
                        color:#72513c;
                        font-size:17px;">
                        {title}
                    </h3>

                    <p style="
                        color:#79695d;
                        font-size:12px;">
                        {description}
                    </p>

                </div>
                """)

                if st.button(
                    f"Open {title}",
                    key=f"module_{index}",
                    use_container_width=True
                ):

                    navigate_to_module(title)

    st.write("")

    # =====================================================
    # UPCOMING EVENTS
    # =====================================================

    render_html("""
    <h2 style="
        color:#fff8ec;
        font-family:Georgia,serif;
        margin:15px 0;">
        Upcoming Wedding Events
    </h2>
    """)

    # Sample events for dashboard preview.

    events = [
        ("12 February 2027", "Mehendi Ceremony", "10:00 AM"),
        ("13 February 2027", "Sangeet Ceremony", "06:00 PM"),
        ("14 February 2027", "Wedding Ceremony", "09:00 AM"),
        ("14 February 2027", "Reception", "06:00 PM")
    ]

    with st.container(border=True):

        for date, event, time in events:

            col1, col2, col3 = st.columns([2, 3, 1])

            col1.write(f"📅 {date}")
            col2.write(f"**{event}**")
            col3.write(time)

    st.write("")

    # =====================================================
    # BUDGET OVERVIEW
    # =====================================================

    render_html("""
    <h2 style="
        color:#fff8ec;
        font-family:Georgia,serif;
        margin:15px 0;">
        Budget Overview
    </h2>
    """)

    with st.container(border=True):

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Budget",
            "₹10,00,000"
        )

        col2.metric(
            "Amount Spent",
            "₹4,00,000"
        )

        st.progress(0.40)

        st.caption(
            "40% of the sample budget has been utilized."
        )
