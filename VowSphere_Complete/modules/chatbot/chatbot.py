
import streamlit as st

from modules.chatbot.ai_service import generate_reply


def render_vowsphere_chatbot(user):

    if not user:
        return

    user_id = user.get("id")
    user_role = user.get("role", "couple")

    if user_id is None:
        return

    # =====================================================
    # SESSION STATE
    # =====================================================

    history_key = f"vowsphere_chat_{user_id}_{user_role}"
    open_key = f"vowsphere_chat_open_{user_id}_{user_role}"
    maximize_key = f"vowsphere_chat_max_{user_id}_{user_role}"

    if history_key not in st.session_state:
        st.session_state[history_key] = []

    if open_key not in st.session_state:
        st.session_state[open_key] = False

    if maximize_key not in st.session_state:
        st.session_state[maximize_key] = False

    history = st.session_state[history_key]
    maximized = st.session_state[maximize_key]

    panel_key = (
        "vowsphere_chat_panel_max"
        if maximized
        else "vowsphere_chat_panel"
    )

    # =====================================================
    # CSS
    # =====================================================

    st.markdown(
        """
        <style>

        /* ==============================================
           FLOATING LAUNCHER
        ============================================== */

        .st-key-vowsphere_chat_launcher {
            position: fixed !important;
            right: 24px !important;
            bottom: 22px !important;
            width: auto !important;
            z-index: 999999 !important;
        }

        .st-key-vowsphere_chat_launcher button {
            background: #285b49 !important;
            color: #ffffff !important;
            border: 1px solid #c5a46d !important;
            border-radius: 30px !important;
            padding: 12px 22px !important;
            font-weight: 600 !important;
            box-shadow: 0 5px 18px rgba(40,70,50,.18) !important;
        }

        .st-key-vowsphere_chat_launcher button:hover {
            background: #1f4939 !important;
        }

        /* ==============================================
           CHAT WINDOW
        ============================================== */

        .st-key-vowsphere_chat_panel,
        .st-key-vowsphere_chat_panel_max {

            position: fixed !important;

            top: 16px !important;
            right: 20px !important;
            bottom: 16px !important;

            width: 480px !important;
            max-width: calc(100vw - 40px) !important;

            height: auto !important;

            background: #f5f0e6 !important;

            border: 1px solid #d8c9ad !important;
            border-radius: 26px !important;

            padding: 0 !important;
            margin: 0 !important;

            overflow: hidden !important;

            box-shadow: 0 14px 42px rgba(45,55,40,.18) !important;

            z-index: 999998 !important;
            box-sizing: border-box !important;
        }

        .st-key-vowsphere_chat_panel_max {
            width: min(900px, calc(100vw - 40px)) !important;
        }

        /* ==============================================
           HEADER
        ============================================== */

        .st-key-vowsphere_chat_header {

            position: absolute !important;

            top: 0 !important;
            left: 0 !important;
            right: 0 !important;

            height: 78px !important;

            background: #eee7da !important;

            border-bottom: 1px solid #ded1ba !important;

            padding: 10px 14px !important;

            z-index: 5 !important;

            box-sizing: border-box !important;
        }

        .st-key-vowsphere_chat_header p {
            color: #294c3d !important;
            margin-bottom: 0 !important;
        }

        .st-key-vowsphere_chat_header
        [data-testid="stCaptionContainer"] {
            color: #897d69 !important;
        }

        /* ==============================================
           ROBOT AVATAR
        ============================================== */

        .vowsphere-robot-avatar {

            width: 44px;
            height: 44px;
            min-width: 44px;

            display: flex;
            align-items: center;
            justify-content: center;

            background: #285b49;
            color: #ffffff;

            border: 2px solid #c5a46d;
            border-radius: 50%;

            font-size: 23px;
        }

        /* ==============================================
           HEADER CONTROLS
        ============================================== */

        .st-key-vowsphere_chat_maximize button,
        .st-key-vowsphere_chat_close button {

            background: #faf7f0 !important;
            color: #285b49 !important;

            border: 1px solid #cbb991 !important;
            border-radius: 50% !important;

            width: 38px !important;
            height: 38px !important;

            min-width: 38px !important;
            padding: 0 !important;

            font-size: 20px !important;
        }

        .st-key-vowsphere_chat_maximize button:hover,
        .st-key-vowsphere_chat_close button:hover {
            background: #e6dac5 !important;
            border-color: #b99d69 !important;
        }

        /* ==============================================
           CONVERSATION AREA
        ============================================== */

        .st-key-vowsphere_chat_body {

            position: absolute !important;

            top: 79px !important;
            left: 0 !important;
            right: 0 !important;
            bottom: 116px !important;

            height: auto !important;
            min-height: 0 !important;

            overflow-y: auto !important;
            overflow-x: hidden !important;

            background: #f5f0e6 !important;

            padding: 14px !important;

            box-sizing: border-box !important;
        }

        .st-key-vowsphere_chat_body
        [data-testid="stChatMessage"] {

            background: #fffdf8 !important;

            border: 1px solid #e6ddce !important;
            border-radius: 18px !important;

            padding: 15px !important;
            margin-bottom: 12px !important;
        }

        .st-key-vowsphere_chat_body
        [data-testid="stChatMessage"] p {

            color: #354b3e !important;
            font-size: 14px !important;
            line-height: 1.65 !important;
        }

        /* ==============================================
           INPUT FOOTER
        ============================================== */

        .st-key-vowsphere_chat_input {

            position: absolute !important;

            left: 0 !important;
            right: 0 !important;
            bottom: 0 !important;

            height: 116px !important;

            background: #f5f0e6 !important;

            border-top: 1px solid #e3d8c6 !important;

            padding: 14px 16px !important;

            z-index: 6 !important;

            box-sizing: border-box !important;
        }

        /* Horizontal message layout */

        .st-key-vowsphere_chat_input
        [data-testid="stHorizontalBlock"] {

            align-items: center !important;
            gap: 10px !important;
        }

        .st-key-vowsphere_chat_input
        [data-testid="column"] {
            min-width: 0 !important;
        }

        /* ==============================================
           MESSAGE TEXT AREA
        ============================================== */

        .st-key-vowsphere_chat_input textarea {

            background: #fffdf8 !important;
            color: #354b3e !important;

            border: 1px solid #d9cbb5 !important;
            border-radius: 17px !important;

            min-height: 64px !important;
            height: 64px !important;

            font-size: 14px !important;
            padding: 12px !important;

            resize: none !important;

            box-sizing: border-box !important;
        }

        .st-key-vowsphere_chat_input textarea:focus {
            border-color: #64846e !important;
            box-shadow: 0 0 0 1px #64846e !important;
        }

        .st-key-vowsphere_chat_input
        [data-testid="InputInstructions"] {
            display: none !important;
        }

        /* ==============================================
           SEND BUTTON
        ============================================== */

        .st-key-vowsphere_chat_input
        [data-testid="stFormSubmitButton"] {
            width: 100% !important;
        }

        .st-key-vowsphere_chat_input
        [data-testid="stFormSubmitButton"] button {

            background: #285b49 !important;
            color: #ffffff !important;

            border: 1px solid #c5a46d !important;
            border-radius: 17px !important;

            height: 64px !important;
            width: 100% !important;

            min-width: 48px !important;

            padding: 0 !important;
            font-size: 23px !important;
        }

        .st-key-vowsphere_chat_input
        [data-testid="stFormSubmitButton"] button p {
            color: #ffffff !important;
        }

        /* ==============================================
           MOBILE
        ============================================== */

        @media (max-width: 480px) {

            .st-key-vowsphere_chat_panel,
            .st-key-vowsphere_chat_panel_max {

                top: 5px !important;
                left: 5px !important;
                right: 5px !important;
                bottom: 5px !important;

                width: auto !important;
                max-width: none !important;

                border-radius: 22px !important;
            }

            .st-key-vowsphere_chat_input {
                padding: 12px 10px !important;
            }

            .st-key-vowsphere_chat_input
            [data-testid="stHorizontalBlock"] {
                gap: 6px !important;
            }
        }

        </style>
        """,
        unsafe_allow_html=True,
    )

    # =====================================================
    # FLOATING LAUNCHER
    # =====================================================

    if not st.session_state[open_key]:

        with st.container(key="vowsphere_chat_launcher"):

            if st.button(
                "🤖 VowSphere AI",
                key=f"open_vowsphere_{user_id}_{user_role}",
            ):
                st.session_state[open_key] = True
                st.session_state[maximize_key] = False
                st.rerun()

        return

    # =====================================================
    # CHAT WINDOW
    # =====================================================

    with st.container(key=panel_key):

        # =================================================
        # HEADER
        # =================================================

        with st.container(key="vowsphere_chat_header"):

            maximize_col, avatar_col, title_col, close_col = st.columns(
                [1, 1, 4, 1],
                vertical_alignment="center",
            )

            with maximize_col:

                with st.container(key="vowsphere_chat_maximize"):

                    icon = "↙" if maximized else "⛶"

                    if st.button(
                        icon,
                        key=f"maximize_vowsphere_{user_id}_{user_role}",
                        help="Maximize or restore chatbot",
                    ):
                        st.session_state[maximize_key] = not maximized
                        st.rerun()

            with avatar_col:

                st.markdown(
                    '<div class="vowsphere-robot-avatar">🤖</div>',
                    unsafe_allow_html=True,
                )

            with title_col:
                st.markdown("**VowSphere AI**")
                st.caption("Your personal wedding assistant")

            with close_col:

                with st.container(key="vowsphere_chat_close"):

                    if st.button(
                        "✕",
                        key=f"close_vowsphere_{user_id}_{user_role}",
                        help="Close chatbot",
                    ):
                        st.session_state[open_key] = False
                        st.session_state[maximize_key] = False
                        st.rerun()

        # =================================================
        # CONVERSATION
        # =================================================

        # No fixed height here. CSS positions this section
        # between the header and the bottom input.

        with st.container(
            key="vowsphere_chat_body",
            border=False,
        ):

            if not history:

                with st.chat_message("assistant", avatar="🤖"):

                    st.markdown(
                        f"""
                        Hello **{user.get('name', 'there')}**! 👋

                        Welcome to **VowSphere AI**.

                        I'm your personal wedding planning assistant.

                        I can help you with:

                        - 💰 Wedding budget and expenses
                        - 👥 Guests and RSVP information
                        - 📅 Wedding events and schedules
                        - ✅ Tasks and deadlines
                        - 🏛️ Venue bookings
                        - 🤝 Vendor bookings
                        - 💡 Wedding planning suggestions

                        **How can I help you today?**
                        """
                    )

            for message in history:

                with st.chat_message(
                    message["role"],
                    avatar=(
                        "🤖"
                        if message["role"] == "assistant"
                        else "👤"
                    ),
                ):
                    st.markdown(message["content"])

        # =================================================
        # BOTTOM MESSAGE INPUT
        # =================================================

        with st.container(key="vowsphere_chat_input"):

            with st.form(
                key=f"chat_form_{user_id}_{user_role}",
                clear_on_submit=True,
            ):

                input_col, send_col = st.columns(
                    [7, 1],
                    vertical_alignment="center",
                    gap="small",
                )

                with input_col:

                    user_message = st.text_area(
                        "Your message",
                        placeholder="Ask about your wedding, budget, guests...",
                        height=64,
                        label_visibility="collapsed",
                    )

                with send_col:

                    submitted = st.form_submit_button(
                        "➤",
                        use_container_width=True,
                    )

            # =================================================
            # PROCESS MESSAGE
            # =================================================

            if submitted:

                if not user_message.strip():

                    st.warning("Please enter a message.")

                else:

                    history.append({
                        "role": "user",
                        "content": user_message.strip(),
                    })

                    try:

                        with st.spinner("VowSphere AI is thinking..."):

                            answer = generate_reply(
                                messages=history,
                                role=user_role,
                                user=user,
                            )

                        history.append({
                            "role": "assistant",
                            "content": answer,
                        })

                    except Exception as error:

                        history.pop()

                        st.error(
                            f"VowSphere AI Error: "
                            f"{type(error).__name__}: {error}"
                        )

                    st.rerun()
