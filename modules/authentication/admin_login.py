
import streamlit as st


def render_admin_login():

    # =====================================================
    # 1. CUSTOM CSS
    # =====================================================

    st.markdown("""
    <style>
    .auth-card {
        background: #fffaf0;
        border: 1px solid #d8bd91;
        border-radius: 16px;
        padding: 30px;
        color: #49372e;
        text-align: center;
    }

    .auth-title {
        font: 34px Georgia, serif;
        color: #594333;
    }

    .auth-subtitle {
        color: #806b58;
        font-size: 14px;
    }

    div[data-testid="stForm"] {
        background: #fffaf0;
        border: 1px solid #d8bd91;
        border-radius: 14px;
        padding: 25px;
    }

    div[data-testid="stForm"] label,
    div[data-testid="stForm"] label p {
        color: #49372e !important;
    }

    div[data-testid="stForm"] input {
        background: white !important;
        color: #33251d !important;
        -webkit-text-fill-color: #33251d !important;
        border: 1px solid #b79560 !important;
    }

    div[data-testid="stForm"] input::placeholder {
        color: #756454 !important;
        -webkit-text-fill-color: #756454 !important;
        opacity: 1 !important;
    }

    div.stButton > button {
        width: 100%;
        min-height: 43px;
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
    # 2. LOGIN CARD
    # =====================================================

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.html("""
        <div class="auth-card">
            <div style="font-size:42px;">👑</div>

            <div class="auth-title">
                Admin Login
            </div>

            <p class="auth-subtitle">
                Sign in to manage the wedding planning system.
            </p>
        </div>
        """)

        # =================================================
        # 3. LOGIN FORM
        # =================================================

        with st.form("admin_login_form"):

            email = st.text_input(
                "Email Address",
                placeholder="Enter admin email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter password"
            )

            submitted = st.form_submit_button(
                "Sign In as Admin",
                use_container_width=True
            )

        # =================================================
        # 4. LOGIN VALIDATION
        # =================================================

        if submitted:

            email_key = email.strip().lower()
            password = password.strip()

            accounts = st.session_state.get("accounts", {})
            account = accounts.get(email_key)

            if not email_key or not password:

                st.error("Please enter email and password.")

            elif (
                account
                and account.get("password") == password
                and account.get("role") == "admin"
            ):

                st.session_state.logged_in = True
                st.session_state.user_role = "admin"
                st.session_state.user_email = email_key
                st.session_state.user_name = account.get(
                    "name", "Administrator"
                )

                st.session_state.page = "admin_page"
                st.query_params["page"] = "admin_page"

                st.success("Admin login successful!")
                st.rerun()

            else:

                st.error("Invalid admin email or password.")

        # =================================================
        # 5. NAVIGATION
        # =================================================

        st.markdown(
            """
            <p style="text-align:center;color:#806b58;">
                Don't have an admin account?
            </p>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            "Create Admin Account",
            use_container_width=True
        ):

            st.session_state.page = "admin_signup"
            st.query_params["page"] = "admin_signup"
            st.rerun()

        if st.button(
            "← Back to Home",
            use_container_width=True
        ):

            st.session_state.page = "landing"
            st.query_params["page"] = "landing"
            st.rerun()

