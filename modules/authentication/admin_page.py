
import streamlit as st


def render_admin_page():

    # =====================================================
    # 1. CUSTOM CSS
    # =====================================================

    st.markdown("""
    <style>
    .admin-header {
        background: linear-gradient(135deg, #fffaf0, #f4e8d5);
        border: 1px solid #d8bd91;
        border-radius: 16px;
        padding: 35px;
        text-align: center;
        margin-bottom: 25px;
    }

    .admin-header h1 {
        color: #594333;
        font-family: Georgia, serif;
        font-size: 36px;
    }

    .admin-header p {
        color: #806b58;
        font-size: 15px;
    }

    .admin-stat {
        background: #fffaf0;
        border: 1px solid #d8bd91;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        min-height: 120px;
    }

    .admin-stat h2 {
        color: #9b7848;
        font-size: 30px;
        margin-bottom: 5px;
    }

    .admin-stat p {
        color: #806b58;
        font-size: 14px;
    }

    div.stButton > button {
        width: 100%;
        min-height: 45px;
        background: #b79560;
        color: white;
        border: 1px solid #d8bd91;
        border-radius: 8px;
        font-weight: 600;
    }

    div.stButton > button:hover {
        background: #8f7048;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

    # =====================================================
    # 2. ADMIN HEADER
    # =====================================================

    admin_name = st.session_state.get(
        "user_name", "Administrator"
    )

    st.html(f"""
    <div class="admin-header">
        <div style="font-size:48px;">👑</div>

        <h1>Welcome, {admin_name}!</h1>

        <p>
            Smart Wedding Planning System |
            Administrator Portal
        </p>

        <p>
            Manage your wedding planning application
            from one central place.
        </p>
    </div>
    """)

    # =====================================================
    # 3. ADMIN STATISTICS
    # =====================================================

    st.subheader("📊 Administration Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="admin-stat">
            <h2>01</h2>
            <p>Administrator Portal</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="admin-stat">
            <h2>08+</h2>
            <p>Management Modules</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="admin-stat">
            <h2>100%</h2>
            <p>Planning Control</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # =====================================================
    # 4. QUICK ACTIONS
    # =====================================================

    st.subheader("⚡ Quick Actions")

    st.write(
        "Access the wedding management application "
        "and its different modules."
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "💍 Open Wedding Dashboard",
            key="open_wedding_dashboard",
            use_container_width=True
        ):

            st.session_state.page = "admin_dashboard"
            st.query_params["page"] = "admin_dashboard"
            st.rerun()

    with col2:

        if st.button(
            "🚪 Logout",
            key="admin_logout",
            use_container_width=True
        ):

            st.session_state.logged_in = False
            st.session_state.user_role = None
            st.session_state.user_email = None
            st.session_state.user_name = None

            st.session_state.page = "landing"
            st.query_params["page"] = "landing"

            st.rerun()

    # =====================================================
    # 5. INFORMATION
    # =====================================================

    st.divider()

    st.subheader("💡 Administration")

    st.info(
        "Use the Wedding Dashboard to access Wedding Profile, "
        "Venue & Vendors, Budget & Expenses, Guests & Invitations, "
        "Events & Tasks, and Database Explorer."
    )

    st.caption(
        "Smart Wedding Planning System | Admin Portal"
    )
