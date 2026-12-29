
import streamlit as st


def render_admin_login():

    st.markdown("""
        <div class="auth-heading">
            <div class="auth-kicker">ADMINISTRATION PORTAL</div>
            <h1>Administrator Sign In</h1>
            <p>Access full wedding planning coordination and system oversight.</p>
        </div>
    """, unsafe_allow_html=True)

    # =====================================================
    # 2. LOGIN CARD
    # =====================================================

    left, center, right = st.columns([1, 1.4, 1])

    with center:

        st.markdown("""
        <div class="auth-card">
            <div style="font-size:2.1rem;">👑</div>
            <div class="auth-title">Admin Login</div>
            <p class="auth-subtitle">
                Sign in to manage the wedding planning system.
            </p>
        </div>
        """, unsafe_allow_html=True)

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

