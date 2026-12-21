
import streamlit as st


def render_landing_page():

    # =====================================================
    # 1. CUSTOM CSS
    # =====================================================

    st.markdown("""
    <style>
    #MainMenu, footer {
        visibility: hidden;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 1350px !important;
        padding-top: 1.5rem !important;
        padding-bottom: 2rem !important;
    }

    .brand-section {
        background: rgba(38, 27, 20, 0.88);
        border: 1px solid rgba(215, 184, 137, 0.5);
        border-radius: 12px;
        padding: 22px 30px;
        margin-bottom: 25px;
    }

    .brand-title {
        font-family: Georgia, serif;
        font-size: 27px;
        font-weight: bold;
        color: #f5dfba;
        letter-spacing: 1px;
    }

    .brand-subtitle {
        color: #fff4e4;
        font-size: 11px;
        letter-spacing: 4px;
        margin-top: 6px;
    }

    .hero-section {
        text-align: center;
        padding: 85px 25px;
        background: rgba(35, 25, 20, 0.75);
        border: 1px solid rgba(215, 184, 137, 0.5);
        border-radius: 18px;
        margin-top: 25px;
        margin-bottom: 55px;
    }

    .hero-label {
        color: #e8c995;
        font-size: 13px;
        letter-spacing: 4px;
        margin-bottom: 25px;
    }

    .hero-title {
        color: #fff8ec;
        font-family: Georgia, serif;
        font-size: clamp(36px, 6vw, 65px);
        line-height: 1.3;
        margin-bottom: 22px;
    }

    .hero-title span {
        color: #e8c995;
        font-style: italic;
    }

    .hero-description {
        color: #f8ead8;
        font-size: 16px;
        line-height: 1.9;
        max-width: 720px;
        margin: auto;
    }

    .section-heading {
        text-align: center;
        font-family: Georgia, serif;
        font-size: 32px;
        color: #fff8ec;
        margin-bottom: 12px;
    }

    .section-description {
        text-align: center;
        color: #f5dfba;
        font-size: 14px;
        margin-bottom: 30px;
    }

    .portal-card {
        background: rgba(255, 250, 242, 0.97);
        border: 1px solid #d8bd91;
        border-radius: 15px;
        padding: 30px 20px;
        text-align: center;
        min-height: 185px;
    }

    .portal-icon {
        font-size: 42px;
        margin-bottom: 12px;
    }

    .portal-title {
        color: #594333;
        font-family: Georgia, serif;
        font-size: 24px;
        margin-bottom: 12px;
    }

    .portal-description {
        color: #806b58;
        font-size: 14px;
        line-height: 1.7;
    }

    .feature-card {
        background: rgba(48, 35, 28, 0.90);
        border: 1px solid rgba(215, 184, 137, 0.5);
        border-radius: 12px;
        padding: 25px 12px;
        text-align: center;
        min-height: 135px;
    }

    .feature-icon {
        font-size: 30px;
        margin-bottom: 12px;
    }

    .feature-title {
        color: #f5dfba;
        font-family: Georgia, serif;
        font-size: 17px;
    }

    .feature-description {
        color: #f8ead8;
        font-size: 12px;
        margin-top: 8px;
        line-height: 1.6;
    }

    div.stButton > button {
        width: 100%;
        min-height: 45px;
        background: #b79560;
        color: white;
        border: 1px solid #d8bd91;
        border-radius: 8px;
        font-weight: 600;
        transition: 0.2s ease;
    }

    div.stButton > button:hover {
        background: #8f7048;
        color: white;
        border-color: #f5dfba;
    }

    .landing-footer {
        text-align: center;
        padding: 45px 10px 20px;
        color: #f5dfba;
        font-size: 13px;
        line-height: 1.8;
    }

    @media (max-width: 768px) {
        .hero-section {
            padding: 45px 15px;
        }

        .hero-description {
            font-size: 14px;
        }

        .brand-title {
            font-size: 20px;
        }
    }
    </style>
    """, unsafe_allow_html=True)

    # =====================================================
    # 2. BRAND HEADER
    # =====================================================

    st.html("""
    <div class="brand-section">
        <div class="brand-title">
            SMART WEDDING PLANNING SYSTEM
        </div>
        <div class="brand-subtitle">
            PLAN • ORGANISE • CELEBRATE
        </div>
    </div>
    """)

    # =====================================================
    # 3. NAVIGATION
    # =====================================================

    nav1, nav2, nav3, nav4 = st.columns(4)

    with nav1:
        if st.button("Home", key="landing_home"):
            st.session_state.page = "landing"
            st.query_params["page"] = "landing"
            st.rerun()

    with nav2:
        if st.button("Admin Login", key="landing_admin"):
            st.session_state.page = "admin_login"
            st.query_params["page"] = "admin_login"
            st.rerun()

    with nav3:
        if st.button("User Login", key="landing_user"):
            st.session_state.page = "user_login"
            st.query_params["page"] = "user_login"
            st.rerun()

    with nav4:
        if st.button("Sign Up", key="landing_signup"):
            st.session_state.page = "user_signup"
            st.query_params["page"] = "user_signup"
            st.rerun()

    # =====================================================
    # 4. HERO SECTION
    # =====================================================

    st.html("""
    <div class="hero-section">

        <div class="hero-label">
            ✦ YOUR BEAUTIFUL BEGINNING STARTS HERE ✦
        </div>

        <div class="hero-title">
            Plan Your Dream Wedding<br>
            <span>Without the Stress</span>
        </div>

        <div class="hero-description">
            Every love story deserves a beautiful celebration.
            Organise your wedding, manage your guests, track your
            budget and bring every little detail together
            in one beautiful place.
        </div>

    </div>
    """)

    # =====================================================
    # 5. PORTAL SECTION
    # =====================================================

    st.html("""
    <div class="section-heading">
        Welcome to Your Wedding Journey
    </div>

    <div class="section-description">
        Choose your portal to get started
    </div>
    """)

    admin_col, user_col = st.columns(2, gap="large")

    with admin_col:

        st.html("""
        <div class="portal-card">
            <div class="portal-icon">👑</div>
            <div class="portal-title">Administrator Portal</div>
            <div class="portal-description">
                Manage wedding profiles, guests, invitations,
                budgets, events, venues and vendors.
            </div>
        </div>
        """)

        if st.button("Admin Login →", key="portal_admin_login"):
            st.session_state.page = "admin_login"
            st.query_params["page"] = "admin_login"
            st.rerun()

    with user_col:

        st.html("""
        <div class="portal-card">
            <div class="portal-icon">💍</div>
            <div class="portal-title">User Portal</div>
            <div class="portal-description">
                Access your wedding information and
                follow your wedding planning progress.
            </div>
        </div>
        """)

        if st.button("User Login →", key="portal_user_login"):
            st.session_state.page = "user_login"
            st.query_params["page"] = "user_login"
            st.rerun()

    # =====================================================
    # 6. FEATURES SECTION
    # =====================================================

    st.html("""
    <div class="section-heading" style="margin-top:55px;">
        Everything You Need for Your Big Day
    </div>

    <div class="section-description">
        One platform. Every wedding detail. Beautifully organised.
    </div>
    """)

    features = [
        (
            "💰",
            "Budget Management",
            "Track expenses and manage your wedding budget."
        ),
        (
            "💌",
            "Guest Management",
            "Organise guest lists and invitations."
        ),
        (
            "📅",
            "Events & Tasks",
            "Schedule events and manage important tasks."
        ),
        (
            "🏛️",
            "Venues & Vendors",
            "Manage venues and wedding service providers."
        )
    ]

    feature_columns = st.columns(4, gap="medium")

    for column, (icon, title, description) in zip(
        feature_columns, features
    ):
        with column:
            st.html(f"""
            <div class="feature-card">
                <div class="feature-icon">{icon}</div>
                <div class="feature-title">{title}</div>
                <div class="feature-description">{description}</div>
            </div>
            """)

    # =====================================================
    # 7. FOOTER
    # =====================================================

    st.html("""
    <div class="landing-footer">

        <div style="
            font-family: Georgia, serif;
            font-size: 21px;
            margin-bottom: 10px;
        ">
            SMART WEDDING PLANNING SYSTEM
        </div>

        Making every wedding moment memorable.

        <br><br>

        © 2026 Smart Wedding Planning System.
        All Rights Reserved.

    </div>
    """)
