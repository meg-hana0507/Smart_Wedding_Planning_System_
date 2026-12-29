
import streamlit as st

from services.auth_service import login_user, register_user


def init_session_state():
    defaults = {
        "logged_in": False,
        "user": None,
        "user_role": None,
        "page": "Dashboard",
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def logout_user():
    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.user_role = None
    st.session_state.page = "Dashboard"

    if "navigation_page" in st.session_state:
        del st.session_state["navigation_page"]

    st.rerun()


def render_login_page():
    st.markdown(
        """
        <div class="auth-heading">
            <div class="auth-kicker">A MORE BEAUTIFUL WAY TO BEGIN</div>
            <h1>VowSphere</h1>
            <p>Thoughtfully plan your once-in-a-lifetime celebration, one beautiful detail at a time.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left, center, right = st.columns([1, 1.35, 1])

    with center:
        with st.container(border=True):
            login_tab, register_tab = st.tabs(
                ["Welcome back", "Create account"]
            )

            with login_tab:
                st.subheader("Sign in")
                st.caption("Continue your wedding planning journey.")

                with st.form("login_form"):
                    email = st.text_input(
                        "Email address",
                        placeholder="you@example.com",
                    )

                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your password",
                    )

                    submitted = st.form_submit_button(
                        "Sign in",
                        use_container_width=True,
                    )

                if submitted:
                    user = login_user(email, password)

                    if user:
                        st.session_state.logged_in = True
                        st.session_state.user = user
                        st.session_state.user_role = user["role"]
                        st.session_state.page = "Dashboard"

                        st.success("Welcome to VowSphere!")
                        st.rerun()

                    else:
                        st.error("Invalid email or password.")

            with register_tab:
                st.subheader("Create your account")
                st.caption("Start organizing your wedding journey.")

                with st.form("register_form"):
                    name = st.text_input(
                        "Full name",
                        placeholder="Your name",
                    )

                    new_email = st.text_input(
                        "Email address",
                        placeholder="you@example.com",
                    )

                    new_password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Create a password",
                    )

                    confirm_password = st.text_input(
                        "Confirm password",
                        type="password",
                        placeholder="Enter it again",
                    )

                    submitted = st.form_submit_button(
                        "Create account",
                        use_container_width=True,
                    )

                if submitted:
                    if not name.strip() or not new_email.strip() or not new_password:
                        st.error("Please complete all fields.")

                    elif new_password != confirm_password:
                        st.error("The passwords do not match.")

                    elif len(new_password) < 8:
                        st.error("Use a password with at least 8 characters.")

                    else:
                        success, message = register_user(
                            name,
                            new_email,
                            new_password,
                        )

                        if success:
                            st.success(
                                "Account created successfully! Please sign in."
                            )
                        else:
                            st.error(message)

    st.markdown(
        """
        <p class="auth-footer">
            Made with care for your once-in-a-lifetime moments.
        </p>
        """,
        unsafe_allow_html=True,
    )
