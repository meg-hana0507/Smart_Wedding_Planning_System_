
import streamlit as st


def render_admin_signup():

    st.markdown("""
        <div class="auth-heading">
            <div class="auth-kicker">ADMINISTRATION PORTAL</div>
            <h1>Admin Registration</h1>
            <p>Create an administrator account to coordinate wedding modules.</p>
        </div>
    """, unsafe_allow_html=True)

    # =====================================================
    # 2. SIGNUP LAYOUT
    # =====================================================

    left, center, right = st.columns([1, 1.4, 1])

    with center:

        st.markdown("""
        <div class="signup-card">
            <div style="font-size:2.1rem;">👑</div>
            <div class="login-title">Admin Registration</div>
            <p class="login-subtitle">
                Create your administrator account
                to manage the wedding planning system.
            </p>
        </div>
        """, unsafe_allow_html=True)

        # =================================================
        # 3. SIGNUP FORM
        # =================================================

        with st.form("admin_signup_form"):

            name = st.text_input(
                "Full Name",
                placeholder="Enter your full name"
            )

            email = st.text_input(
                "Email Address",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Create your password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Re-enter your password"
            )

            submitted = st.form_submit_button(
                "Create Admin Account",
                use_container_width=True
            )

        # =================================================
        # 4. SIGNUP VALIDATION
        # =================================================

        if submitted:

            name = name.strip()
            email_key = email.strip().lower()

            accounts = st.session_state.setdefault(
                "accounts", {}
            )

            if not name or not email_key or not password or not confirm_password:

                st.error("All fields are required.")

            elif (
                "@" not in email_key
                or "." not in email_key.split("@")[-1]
            ):

                st.error("Enter a valid email address.")

            elif len(password) < 8:

                st.error(
                    "Password must contain at least 8 characters."
                )

            elif password != confirm_password:

                st.error("Passwords do not match.")

            elif email_key in accounts:

                st.error("This email is already registered.")

            else:

                accounts[email_key] = {
                    "name": name,
                    "email": email_key,
                    "password": password,
                    "role": "admin"
                }

                st.session_state.accounts = accounts

                st.success(
                    "Admin account created successfully!"
                )

                st.session_state.page = "admin_login"
                st.query_params["page"] = "admin_login"

                st.rerun()

        # =================================================
        # 5. NAVIGATION BUTTONS
        # =================================================

        if st.button(
            "Already registered? Login",
            use_container_width=True
        ):

            st.session_state.page = "admin_login"
            st.query_params["page"] = "admin_login"
            st.rerun()

        if st.button(
            "← Back to Home",
            use_container_width=True
        ):

            st.session_state.page = "landing"
            st.query_params["page"] = "landing"
            st.rerun()
