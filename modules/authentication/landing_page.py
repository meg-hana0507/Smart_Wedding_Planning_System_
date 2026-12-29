import streamlit as st


def render_landing_page():
    """Render the VowSphere-styled landing page for Smart Wedding Planning System."""
    st.markdown("""
        <style>
        #MainMenu, footer { visibility: hidden; }
        </style>
    """, unsafe_allow_html=True)

    # =====================================================
    # 1. NAVIGATION BAR
    # =====================================================
    nav1, nav2, nav3, nav4 = st.columns(4)

    with nav1:
        if st.button("Home", key="landing_home", use_container_width=True):
            st.session_state.page = "landing"
            st.query_params["page"] = "landing"
            st.rerun()

    with nav2:
        if st.button("Admin Login", key="landing_admin", use_container_width=True):
            st.session_state.page = "admin_login"
            st.query_params["page"] = "admin_login"
            st.rerun()

    with nav3:
        if st.button("User Login", key="landing_user", use_container_width=True):
            st.session_state.page = "user_login"
            st.query_params["page"] = "user_login"
            st.rerun()

    with nav4:
        if st.button("Sign Up", key="landing_signup", use_container_width=True):
            st.session_state.page = "user_signup"
            st.query_params["page"] = "user_signup"
            st.rerun()

    # =====================================================
    # 2. EDITORIAL HERO SECTION
    # =====================================================
    st.markdown("""
        <div class="auth-heading">
            <div class="auth-kicker">A MORE BEAUTIFUL WAY TO BEGIN • PLAN • ORGANISE • CELEBRATE</div>
            <h1>Smart Wedding Planning</h1>
            <p>
                Thoughtfully plan your once-in-a-lifetime celebration, one beautiful detail at a time.
                Organise your wedding profile, manage guests, track budgets, and coordinate events in one place.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # =====================================================
    # 3. PORTAL SECTION
    # =====================================================
    st.markdown(
        """
        <div class="section-heading" style="text-align:center;">Welcome to Your Wedding Journey</div>
        <p class="section-description" style="text-align:center;">Choose your portal to get started</p>
        """,
        unsafe_allow_html=True,
    )

    admin_col, user_col = st.columns(2, gap="large")

    with admin_col:
        st.markdown("""
            <div class="portal-card">
                <div class="portal-icon">👑</div>
                <div class="portal-title">Administrator Portal</div>
                <div class="portal-description">
                    Manage wedding profiles, guests, invitations,
                    budgets, events, venues, and vendors.
                </div>
            </div>
        """, unsafe_allow_html=True)

        if st.button("Admin Login →", key="portal_admin_login", use_container_width=True):
            st.session_state.page = "admin_login"
            st.query_params["page"] = "admin_login"
            st.rerun()

    with user_col:
        st.markdown("""
            <div class="portal-card">
                <div class="portal-icon">💍</div>
                <div class="portal-title">User Portal</div>
                <div class="portal-description">
                    Access your personal wedding workspace and
                    follow your wedding planning progress.
                </div>
            </div>
        """, unsafe_allow_html=True)

        if st.button("User Login →", key="portal_user_login", use_container_width=True):
            st.session_state.page = "user_login"
            st.query_params["page"] = "user_login"
            st.rerun()

    # =====================================================
    # 4. FEATURES SECTION
    # =====================================================
    st.markdown(
        """
        <div class="section-heading" style="text-align:center; margin-top:2.4rem;">
            Everything You Need for Your Big Day
        </div>
        <p class="section-description" style="text-align:center;">
            One platform. Every wedding detail. Beautifully organised.
        </p>
        """,
        unsafe_allow_html=True,
    )

    features = [
        ("💰", "Budget Management", "Track expenses and manage your wedding budget."),
        ("💌", "Guest Management", "Organise guest lists and RSVP invitations."),
        ("📅", "Events & Tasks", "Schedule ceremonies and track preparation tasks."),
        ("🏛️", "Venues & Vendors", "Explore venues and manage service providers."),
    ]

    feature_columns = st.columns(4, gap="medium")

    for column, (icon, title, description) in zip(feature_columns, features):
        with column:
            st.markdown(f"""
                <div class="feature-card">
                    <div class="feature-icon">{icon}</div>
                    <div class="feature-title">{title}</div>
                    <div class="feature-description">{description}</div>
                </div>
            """, unsafe_allow_html=True)

    # =====================================================
    # 5. FOOTER
    # =====================================================
    st.markdown("""
        <div class="landing-footer">
            <strong>Smart Wedding Planning System</strong> — Making every wedding moment memorable. © 2026
        </div>
    """, unsafe_allow_html=True)
