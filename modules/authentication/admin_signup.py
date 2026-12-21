
import streamlit as st


def render_admin_signup():

    # =====================================================
    # 1. CUSTOM CSS
    # =====================================================

    st.markdown("""
    <style>
    .signup-card {
        background: #fffaf0;
        border: 1px solid #d8bd91;
        border-radius: 15px;
        padding: 25px;
        text-align: center;
        margin-bottom: 15px;
    }

    .signup-card h2 {
        color: #594333;
        font-family: Georgia, serif;
    }

    .signup-card p {
        color: #806b58;
    }

    div[data-testid="stForm"] {
        background: #fffaf0;
        border: 1px solid #d8bd91;
        border-radius: 15px;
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
    # 2. SIGNUP LAYOUT
    # =====================================================

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.html("""
        <div class="signup-card">
            <div style="font-size:42px;">👑</div>

            <h2>Admin Registration</h2>

            <p>
                Create your administrator account
                to manage the wedding planning system.
            </p>
        </div>
        """)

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
