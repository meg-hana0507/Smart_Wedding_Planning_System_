

import streamlit as st
from datetime import date

from modules.wedding_profile import (
    get_wedding_profile,
    create_wedding_profile,
    update_wedding_profile,
)


def render_wedding_profile(user):

    profile = get_wedding_profile(user["id"])

    # ---------------- PAGE HEADER ----------------

    st.markdown("""
        <div class="profile-hero">
            <div class="profile-hero-label">YOUR LOVE STORY</div>
            <h1>Wedding Profile</h1>
            <p>All the beautiful details of your special celebration, in one place.</p>
        </div>
    """, unsafe_allow_html=True)

    # ---------------- PROFILE SUMMARY ----------------

    if profile:
        bride_name = profile.bride_name or "Bride"
        groom_name = profile.groom_name or "Groom"
        location_name = profile.location or "Location not added"
        wedding_day = profile.wedding_date
        total_budget = profile.total_budget or 0

        st.markdown(f"""
            <div class="profile-summary-card">
                <div class="profile-summary-label">YOUR SPECIAL DAY</div>
                <div class="profile-summary-names">
                    {bride_name} <span>&</span> {groom_name}
                </div>
                <div class="profile-summary-location">
                    ♡ &nbsp; {location_name}
                </div>
                <div class="profile-summary-details">
                    <div>
                        <small>WEDDING DATE</small>
                        <strong>{wedding_day.strftime("%d %B %Y") if wedding_day else "Not added"}</strong>
                    </div>
                    <div>
                        <small>TOTAL BUDGET</small>
                        <strong>₹{total_budget:,.0f}</strong>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)

    else:
        st.info(
            "Your wedding profile is waiting to be created. "
            "Add your details below to begin."
        )

    # ---------------- FORM HEADING ----------------

    st.markdown("""
        <div class="profile-form-heading">
            <h3>♡ &nbsp; Celebration details</h3>
            <p>Fill in the details below. You can update them anytime.</p>
        </div>
    """, unsafe_allow_html=True)

    # ---------------- PROFILE FORM ----------------

    with st.form("wedding_profile_form"):

        col1, col2 = st.columns(2)

        with col1:
            bride = st.text_input(
                "Bride's name",
                value=profile.bride_name if profile else "",
                placeholder="Enter bride's name",
            )

        with col2:
            groom = st.text_input(
                "Groom's name",
                value=profile.groom_name if profile else "",
                placeholder="Enter groom's name",
            )

        col3, col4 = st.columns(2)

        with col3:
            wedding_date = st.date_input(
                "Wedding date",
                value=(
                    profile.wedding_date
                    if profile and profile.wedding_date
                    else date.today()
                ),
                min_value=date(1900, 1, 1),
                max_value=date(2100, 12, 31),
                format="DD/MM/YYYY",
            )

        with col4:
            location = st.text_input(
                "Wedding location",
                value=profile.location if profile and profile.location else "",
                placeholder="Enter city or wedding venue",
            )

        budget = st.number_input(
            "Total wedding budget (₹)",
            min_value=0.0,
            value=float(profile.total_budget or 0) if profile else 0.0,
            step=10000.0,
            format="%.2f",
        )

        st.markdown(
            "<div class='profile-form-note'>"
            "♡ &nbsp; Your celebration details can be edited whenever needed."
            "</div>",
            unsafe_allow_html=True,
        )

        submitted = st.form_submit_button(
            "Update wedding profile" if profile else "Save wedding profile",
            use_container_width=True,
        )

    # ---------------- SAVE / UPDATE ----------------

    if submitted:

        if not bride.strip() or not groom.strip():
            st.error("Please enter both the bride's and groom's names.")

        else:
            if profile:
                success = update_wedding_profile(
                    user["id"],
                    bride.strip(),
                    groom.strip(),
                    wedding_date,
                    location.strip(),
                    budget,
                )

                if success:
                    st.success("Your wedding profile has been updated!")
                    st.rerun()
                else:
                    st.error("Unable to update your wedding profile.")

            else:
                created = create_wedding_profile(
                    user["id"],
                    bride.strip(),
                    groom.strip(),
                    wedding_date,
                    location.strip(),
                    budget,
                )

                if created:
                    st.success("Your wedding profile has been created!")
                    st.rerun()
                else:
                    st.error("Unable to create your wedding profile.")
