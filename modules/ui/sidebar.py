
import streamlit as st


def render_sidebar():

    # =====================================================
    # 1. SIDEBAR BRAND
    # =====================================================

    st.sidebar.markdown(
        """
        <div class="sidebar-brand">
            <div class="brand-icon">💍</div>
            <h2>Wedding Planner</h2>
            <p>SMART WEDDING PLANNING SYSTEM</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # =====================================================
    # 2. WORKSPACE SECTION
    # =====================================================

    st.sidebar.markdown(
        '<div class="sidebar-section">WORKSPACE</div>',
        unsafe_allow_html=True
    )

    workspace_pages = {
        "Dashboard": "🏠",
        "Wedding Profile": "👰",
        "Venue & Vendors": "🏛️",
        "Budget & Expenses": "💰",
        "Guests & Invitations": "👥",
        "Events & Tasks": "📅"
    }

    system_pages = {
        "Database Explorer": "🗄️"
    }

    # =====================================================
    # 3. SESSION STATE
    # =====================================================

    st.session_state.setdefault(
        "selected_page",
        "Dashboard"
    )

    # =====================================================
    # 4. RESTORE PAGE FROM URL
    # =====================================================

    url_page = st.query_params.get("module")

    all_pages = {
        **workspace_pages,
        **system_pages
    }

    if url_page in all_pages:

        if st.session_state.selected_page != url_page:
            st.session_state.selected_page = url_page

    # =====================================================
    # 5. WORKSPACE NAVIGATION
    # =====================================================

    for page, icon in workspace_pages.items():

        is_active = (
            st.session_state.selected_page == page
        )

        if st.sidebar.button(
            f"{icon}   {page}",
            key=f"nav_{page}",
            use_container_width=True,
            type="primary" if is_active else "secondary"
        ):

            st.session_state.selected_page = page

            # Synchronize browser URL.
            st.query_params["page"] = "dashboard"
            st.query_params["module"] = page

            st.rerun()

    # =====================================================
    # 6. SYSTEM NAVIGATION
    # =====================================================

    st.sidebar.markdown("---")

    st.sidebar.markdown(
        '<div class="sidebar-section">SYSTEM</div>',
        unsafe_allow_html=True
    )

    for page, icon in system_pages.items():

        is_active = (
            st.session_state.selected_page == page
        )

        if st.sidebar.button(
            f"{icon}   {page}",
            key=f"nav_{page}",
            use_container_width=True,
            type="primary" if is_active else "secondary"
        ):

            st.session_state.selected_page = page

            st.query_params["page"] = "dashboard"
            st.query_params["module"] = page

            st.rerun()

    # =====================================================
    # 7. SIDEBAR FOOTER
    # =====================================================

    st.sidebar.markdown("---")

    admin_name = st.session_state.get(
        "user_name",
        "Wedding Admin"
    )

    st.sidebar.markdown(
        f"""
        <div class="sidebar-footer">
            <div class="admin-avatar">M</div>
            <div>
                <strong>{admin_name}</strong>
                <p>Administrator</p>
            </div>
        </div>

        <div class="sidebar-tagline">
            Plan beautifully. Celebrate forever. 💍
        </div>
        """,
        unsafe_allow_html=True
    )

    # =====================================================
    # 8. RETURN SELECTED MODULE
    # =====================================================

    return st.session_state.selected_page
