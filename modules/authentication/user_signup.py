
import streamlit as st
import hashlib
import secrets

from database.database import SessionLocal
from database.models import User


def hash_password(password):
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        600000
    ).hex()

    return f"pbkdf2_sha256${salt}${password_hash}"


def render_user_signup():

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
    # 1. SIGNUP LAYOUT
    # =====================================================

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.html("""
        <div class="signup-card">
            <div style="font-size:42px;">💍</div>
            <h2>Create Your Account</h2>
            <p>
                Register to start planning and organising
                your dream wedding.
            </p>
        </div>
        """)

        # =================================================
        # 2. SIGNUP FORM
        # =================================================

        with st.form("user_signup_form"):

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
                "Create Account",
                use_container_width=True
            )

        # =================================================
        # 3. DATABASE REGISTRATION
        # =================================================

        if submitted:

            name = name.strip()
            email_key = email.strip().lower()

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

            else:

                db = SessionLocal()

                try:

                    existing_user = db.query(User).filter(
                        User.email == email_key
                    ).first()

                    if existing_user:

                        st.error(
                            "This email is already registered."
                        )

                    else:

                        new_user = User(
                            name=name,
                            email=email_key,
                            password_hash=hash_password(password)
                        )

                        db.add(new_user)
                        db.commit()
                        db.refresh(new_user)

                        st.success(
                            "Account created successfully!"
                        )

                        st.session_state.page = "user_login"
                        st.query_params["page"] = "user_login"

                        st.rerun()

                except Exception as e:

                    db.rollback()
                    st.error(
                        f"Registration failed: {str(e)}"
                    )

                finally:

                    db.close()

        # =================================================
        # 4. NAVIGATION
        # =================================================

        if st.button(
            "Already have an account? Login",
            use_container_width=True
        ):

            st.session_state.page = "user_login"
            st.query_params["page"] = "user_login"
            st.rerun()

        if st.button(
            "← Back to Home",
            use_container_width=True
        ):

            st.session_state.page = "landing"
            st.query_params["page"] = "landing"
            st.rerun()
