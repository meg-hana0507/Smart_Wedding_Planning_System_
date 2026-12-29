import streamlit as st


def render_sidebar():

    # =====================================================
    # 1. SIDEBAR BRAND
    # =====================================================

    st.sidebar.markdown(
        """
        <div class="sidebar-brand">
            <div class="brand-icon">💍</div>
            <h2>Smart Wedding</h2>
            <p>THE WEDDING EDIT · PLANNING SUITE</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # =====================================================
    # 2. WORKSPACE SECTION
    # =====================================================

    st.sidebar.markdown(
        '<div class="sidebar-section">YOUR PLANNING</div>',
        unsafe_allow_html=True,
    )

    workspace_pages = {
        "Dashboard": "🏠",
        "Wedding Profile": "👰",
        "Venue & Vendors": "🏛️",
        "Budget & Expenses": "💰",
        "Guests & Invitations": "👥",
        "Events & Tasks": "📅",
    }

    system_pages = {
        "Database Explorer": "🗄️",
    }

    # =====================================================
    # 3. SESSION STATE
    # =====================================================

    st.session_state.setdefault("selected_page", "Dashboard")

    # =====================================================
    # 4. RESTORE PAGE FROM URL
    # =====================================================

    url_page = st.query_params.get("module")
    all_pages = {**workspace_pages, **system_pages}

    if url_page in all_pages and st.session_state.selected_page != url_page:
        st.session_state.selected_page = url_page

    # =====================================================
    # 5. WORKSPACE NAVIGATION
    # =====================================================

    for page, icon in workspace_pages.items():
        is_active = st.session_state.selected_page == page
        if st.sidebar.button(
            f"{icon}   {page}",
            key=f"nav_{page}",
            use_container_width=True,
            type="primary" if is_active else "secondary",
        ):
            st.session_state.selected_page = page
            st.query_params["page"] = "dashboard"
            st.query_params["module"] = page
            st.rerun()

    # =====================================================
    # 6. SYSTEM NAVIGATION
    # =====================================================

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        '<div class="sidebar-section">SYSTEM</div>',
        unsafe_allow_html=True,
    )

    for page, icon in system_pages.items():
        is_active = st.session_state.selected_page == page
        if st.sidebar.button(
            f"{icon}   {page}",
            key=f"nav_{page}",
            use_container_width=True,
            type="primary" if is_active else "secondary",
        ):
            st.session_state.selected_page = page
            st.query_params["page"] = "dashboard"
            st.query_params["module"] = page
            st.rerun()

    # =====================================================
    # 7. SIDEBAR FOOTER & LOGOUT
    # =====================================================

    st.sidebar.markdown("---")

    user_name = st.session_state.get("user_name") or "Wedding Planner"
    user_role = st.session_state.get("user_role") or "user"
    role_label = "Administrator" if user_role == "admin" else "Wedding Couple"
    avatar_letter = user_name.strip()[0].upper() if user_name.strip() else "W"

    st.sidebar.markdown(
        f"""
        <div class="sidebar-footer">
            <div class="admin-avatar">{avatar_letter}</div>
            <div>
                <strong>{user_name}</strong>
                <p>{role_label}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.sidebar.button("🚪   Log out", key="sidebar_logout", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.user_role = None
        st.session_state.user_id = None
        st.session_state.user_email = None
        st.session_state.user_name = None
        st.session_state.selected_page = "Dashboard"
        st.session_state.page = "landing"
        st.query_params.clear()
        st.query_params["page"] = "landing"
        st.rerun()

    st.sidebar.markdown(
        '<div class="sidebar-tagline">Plan beautifully. Celebrate forever. 💍</div>',
        unsafe_allow_html=True,
    )

    return st.session_state.selected_page
