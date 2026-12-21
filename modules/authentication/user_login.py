


import streamlit as st
import hashlib
import hmac
import secrets

from database.database import SessionLocal
from database.models import User


# =========================================================
# 1. PASSWORD HASHING
# =========================================================

def hash_password(password):

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        600000
    ).hex()

    return f"pbkdf2_sha256${salt}${password_hash}"


# =========================================================
# 2. PASSWORD VERIFICATION
# =========================================================

def verify_password(password, stored_hash):

    try:

        algorithm, salt, expected_hash = stored_hash.split("$")

        if algorithm != "pbkdf2_sha256":
            return False

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            600000
        ).hex()

        return hmac.compare_digest(
            calculated_hash,
            expected_hash
        )

    except (ValueError, AttributeError, TypeError):
        return False


# =========================================================
# 3. CUSTOM CSS
# =========================================================

def render_user_login():

    st.markdown("""
    <style>

    .login-card {
        background: #fffaf0;
        border: 1px solid #d8bd91;
        border-radius: 16px;
        padding: 30px;
        text-align: center;
        margin-bottom: 15px;
    }

    .login-title {
        font: 34px Georgia, serif;
        color: #594333;
    }

    .login-subtitle {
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
    # 4. LOGIN LAYOUT
    # =====================================================

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.html("""
        <div class="login-card">

            <div style="font-size:42px;">💍</div>

            <div class="login-title">
                User Login
            </div>

            <p class="login-subtitle">
                Welcome back! Sign in to manage your wedding plans.
            </p>

        </div>
        """)


        # =================================================
        # 5. LOGIN FORM
        # =================================================

        with st.form("user_login_form"):

            email = st.text_input(
                "Email Address",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            remember = st.checkbox("Remember me")

            submitted = st.form_submit_button(
                "Sign In",
                use_container_width=True
            )


        # =================================================
        # 6. LOGIN VALIDATION
        # =================================================

        if submitted:

            email_key = email.strip().lower()

            accounts = st.session_state.get(
                "accounts", {}
            )

            account = accounts.get(email_key)

            if not email_key or not password:

                st.error(
                    "Please enter email and password."
                )

            else:

                db = SessionLocal()

                try:

                    # -------------------------------------
                    # OPTION 1: DATABASE LOGIN
                    # -------------------------------------

                    user = db.query(User).filter(
                        User.email == email_key
                    ).first()

                    if (
                        user
                        and verify_password(
                            password,
                            user.password_hash
                        )
                    ):

                        st.session_state.logged_in = True
                        st.session_state.user_role = "user"

                        st.session_state.user_id = user.id
                        st.session_state.user_email = user.email
                        st.session_state.user_name = user.name

                        st.session_state.remember_user = remember


                    # -------------------------------------
                    # OPTION 2: DEMO ACCOUNT LOGIN
                    # -------------------------------------

                    elif (
                        account
                        and account.get("password") == password
                        and account.get("role") == "user"
                    ):

                        # Find existing demo user in database
                        demo_user = db.query(User).filter(
                            User.email == email_key
                        ).first()

                        # Create database record if missing
                        if not demo_user:

                            demo_user = User(
                                name=account.get(
                                    "name",
                                    "Wedding User"
                                ),
                                email=email_key,
                                password_hash=hash_password(password)
                            )

                            db.add(demo_user)
                            db.commit()
                            db.refresh(demo_user)

                        # Store actual database user ID
                        st.session_state.logged_in = True
                        st.session_state.user_role = "user"

                        st.session_state.user_id = demo_user.id
                        st.session_state.user_email = demo_user.email
                        st.session_state.user_name = demo_user.name

                        st.session_state.remember_user = remember


                    # -------------------------------------
                    # OPTION 3: INVALID LOGIN
                    # -------------------------------------

                    else:

                        st.error(
                            "Invalid email address or password."
                        )

                        st.stop()


                    # -------------------------------------
                    # REDIRECT AFTER SUCCESSFUL LOGIN
                    # -------------------------------------

                    st.session_state.page = "user_dashboard"

                    st.session_state.selected_page = "Dashboard"

                    st.query_params["page"] = "user_dashboard"

                    st.rerun()


                except Exception as e:

                    db.rollback()

                    st.error(
                        f"Login error: {str(e)}"
                    )

                finally:

                    db.close()


        # =================================================
        # 7. NAVIGATION
        # =================================================

        if st.button(
            "Create New Account",
            use_container_width=True
        ):

            st.session_state.page = "user_signup"

            st.query_params["page"] = "user_signup"

            st.rerun()


        if st.button(
            "← Back to Home",
            use_container_width=True
        ):

            st.session_state.page = "landing"

            st.query_params["page"] = "landing"

            st.rerun()
