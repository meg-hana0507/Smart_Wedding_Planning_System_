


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
        <div class="auth-heading">
            <div class="auth-kicker">A MORE BEAUTIFUL WAY TO BEGIN</div>
            <h1>Welcome Back</h1>
            <p>Sign in to continue organizing your wedding journey.</p>
        </div>
    """, unsafe_allow_html=True)

    # =====================================================
    # 4. LOGIN LAYOUT
    # =====================================================

    left, center, right = st.columns([1, 1.4, 1])

    with center:

        st.markdown("""
        <div class="login-card">
            <div style="font-size:2.1rem;">💍</div>
            <div class="login-title">User Login</div>
            <p class="login-subtitle">
                Welcome back! Sign in to manage your wedding plans.
            </p>
        </div>
        """, unsafe_allow_html=True)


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
