
import streamlit as st
from datetime import date
from html import escape

from database.database import SessionLocal
from database.models import User, WeddingProfile

# Existing chatbot service
from backend.chatbot.chatbot_service import process_chat_message


# =========================================================
# 1. PAGE HEADER
# =========================================================

def render_wedding_profile():

    st.markdown("""
    <style>
    .wedding-header {
        padding: 15px 0 20px 0;
    }

    .wedding-header h1 {
        color: #fff8ec;
        font-family: Georgia, serif;
        font-size: 42px;
    }

    .wedding-header p {
        color: #f4e7d4;
        font-size: 15px;
    }

    .assistant-card {
        background: #fffaf0;
        border: 1px solid #d8bd91;
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 15px;
    }

    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="wedding-header">
        <h1>Wedding Profile</h1>
        <p>Manage your couple details and special day information.</p>
    </div>
    """, unsafe_allow_html=True)

    # =====================================================
    # 2. GET LOGGED-IN USER
    # =====================================================

    current_user_id = st.session_state.get("user_id")

    if not current_user_id:
        st.error("Your user session is missing. Please log in again.")
        return

    db = SessionLocal()

    try:

        account = db.query(User).filter(
            User.id == current_user_id
        ).first()

        if not account:
            st.error("User account not found. Please log in again.")
            return

        st.success(f"Welcome, {account.name}!")

        profile = db.query(WeddingProfile).filter(
            WeddingProfile.user_id == current_user_id
        ).first()

        # =================================================
        # 3. WEDDING PROFILE FORM
        # =================================================

        st.subheader("💑 Couple Information")

        with st.form("wedding_profile_form"):

            col1, col2 = st.columns(2)

            with col1:
                bride_name = st.text_input(
                    "Bride Name *",
                    value=profile.bride_name if profile else "",
                    placeholder="Enter bride name"
                )

            with col2:
                groom_name = st.text_input(
                    "Groom Name *",
                    value=profile.groom_name if profile else "",
                    placeholder="Enter groom name"
                )

            st.markdown("### 📅 Wedding Details")

            col3, col4 = st.columns(2)

            with col3:
                wedding_date = st.date_input(
                    "Wedding Date *",
                    value=profile.wedding_date if profile else date.today()
                )

            with col4:
                location = st.text_input(
                    "Wedding Location *",
                    value=profile.location if profile else "",
                    placeholder="City, State"
                )

            st.markdown("### 💰 Financial Information")

            total_budget = st.number_input(
                "Total Wedding Budget (₹)",
                min_value=0.0,
                value=float(profile.total_budget or 0) if profile else 0.0,
                step=10000.0,
                format="%.2f"
            )

            submitted = st.form_submit_button(
                "💾 Save Wedding Profile",
                type="primary",
                use_container_width=True
            )

        # =================================================
        # 4. SAVE PROFILE
        # =================================================

        if submitted:

            bride_value = bride_name.strip()
            groom_value = groom_name.strip()
            location_value = location.strip()

            if not bride_value:
                st.error("Please enter the bride's name.")

            elif not groom_value:
                st.error("Please enter the groom's name.")

            elif not location_value:
                st.error("Please enter the wedding location.")

            else:

                try:

                    if profile:

                        profile.bride_name = bride_value
                        profile.groom_name = groom_value
                        profile.wedding_date = wedding_date
                        profile.location = location_value
                        profile.total_budget = total_budget

                    else:

                        new_profile = WeddingProfile(
                            user_id=current_user_id,
                            bride_name=bride_value,
                            groom_name=groom_value,
                            wedding_date=wedding_date,
                            location=location_value,
                            total_budget=total_budget
                        )

                        db.add(new_profile)

                    db.commit()

                    st.success("Wedding profile saved successfully!")
                    st.rerun()

                except Exception as error:

                    db.rollback()
                    st.error(f"Unable to save profile: {error}")

        # =================================================
        # 5. PROFILE OVERVIEW
        # =================================================

        saved_profile = db.query(WeddingProfile).filter(
            WeddingProfile.user_id == current_user_id
        ).first()

        if saved_profile:

            st.divider()
            st.subheader("✨ Wedding Profile Overview")

            safe_bride = escape(saved_profile.bride_name or "")
            safe_groom = escape(saved_profile.groom_name or "")
            safe_location = escape(saved_profile.location or "")

            st.markdown(f"""
            <div style="
                background:#fffaf0;
                padding:25px;
                border-radius:15px;
                border:1px solid #d8c19e;
                text-align:center;">

                <div style="font-size:36px;">💍</div>

                <h2 style="
                    color:#72513c;
                    font-family:Georgia,serif;">
                    {safe_bride} &amp; {safe_groom}
                </h2>

                <p style="color:#79695d;">
                    📍 {safe_location}
                </p>

            </div>
            """, unsafe_allow_html=True)

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "📅 Wedding Date",
                saved_profile.wedding_date.strftime("%d %b %Y")
            )

            col2.metric(
                "💰 Total Budget",
                f"₹{saved_profile.total_budget:,.0f}"
            )

            col3.metric(
                "🆔 Profile ID",
                saved_profile.id
            )

        else:

            st.info("Save your wedding profile to see your overview.")

        # =================================================
        # 6. AI WEDDING PLANNING ASSISTANT
        # =================================================

        st.divider()

        st.subheader("✨ AI Wedding Planning Assistant")

        st.markdown("""
        <div class="assistant-card">
            <h3 style="color:#72513c;">💍 Wedding Assistant</h3>
            <p style="color:#79695d;">
                Hello! I'm your Smart Wedding Planning Assistant.
                Ask me anything about your wedding.
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Separate conversation for each user
        chat_key = f"wedding_chat_{current_user_id}"

        if chat_key not in st.session_state:

            st.session_state[chat_key] = [
                {
                    "role": "assistant",
                    "message": (
                        f"Hello {account.name}! 💍 "
                        "How can I help you plan your wedding?"
                    ),
                    "module": "general"
                }
            ]

        # =================================================
        # 7. QUICK QUESTIONS
        # =================================================

        quick_questions = [
            "Show my wedding profile details",
            "Show my venue and vendor details",
            "Give me my budget summary",
            "Show my guest list and invitation status",
            "Show my event schedule and pending tasks",
            "Give me an overall wedding summary"
        ]

        st.markdown("#### Quick Questions")

        cols = st.columns(3)

        for index, question in enumerate(quick_questions):

            with cols[index % 3]:

                if st.button(
                    question,
                    key=f"quick_chat_{current_user_id}_{index}",
                    use_container_width=True
                ):

                    st.session_state[
                        f"pending_chat_{current_user_id}"
                    ] = question

                    st.rerun()

        # =================================================
        # 8. CHAT HISTORY
        # =================================================

        st.markdown("#### Conversation")

        for message in st.session_state[chat_key]:

            with st.chat_message(message["role"]):

                st.write(message["message"])

                if message.get("module"):
                    st.caption(
                        f"Answered by: {message['module'].upper()} MODULE"
                    )

        # =================================================
        # 9. CLEAR CHAT
        # =================================================

        if st.button(
            "🗑️ Clear Chat",
            key=f"clear_chat_{current_user_id}"
        ):

            st.session_state[chat_key] = [
                {
                    "role": "assistant",
                    "message": "Hello! How can I help you plan your wedding? 💍",
                    "module": "general"
                }
            ]

            st.rerun()

        # =================================================
        # 10. CHAT INPUT
        # =================================================

        pending_question = st.session_state.pop(
            f"pending_chat_{current_user_id}",
            ""
        )

        question = st.chat_input(
            "Ask anything about your wedding..."
        )

        if pending_question:
            question = pending_question

        # =================================================
        # 11. PROCESS CHATBOT RESPONSE
        # =================================================

        if question:

            st.session_state[chat_key].append({
                "role": "user",
                "message": question
            })

            with st.chat_message("user"):
                st.write(question)

            with st.chat_message("assistant"):

                with st.spinner("Wedding Assistant is thinking..."):

                    try:

                        response = process_chat_message(question)

                        reply = response.get(
                            "reply",
                            "No response received."
                        )

                        module = response.get(
                            "module",
                            "general"
                        )

                        st.write(reply)

                        st.caption(
                            f"Answered by: {module.upper()} MODULE"
                        )

                        st.session_state[chat_key].append({
                            "role": "assistant",
                            "message": reply,
                            "module": module
                        })

                    except Exception as chatbot_error:

                        st.error(
                            "Unable to connect to your chatbot service."
                        )

                        st.exception(chatbot_error)

    except Exception as error:

        st.error(f"Unable to load wedding profile: {error}")

    finally:

        db.close()
