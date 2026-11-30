# ============================================================
# MODULE 4: GUEST INSIGHTS
#
# Dashboard  - Show overall guest totals
# Analytics  - Show category and food-preference charts
# Reminders  - Prepare reminders for pending RSVP responses
# ============================================================
 
import pandas as pd
import streamlit as st


# -------------------- CONSTANTS --------------------

INVITATION_STATUSES = ["Not Sent", "Sent"]

RSVP_STATUSES = ["Pending", "Accepted", "Declined"]


# -------------------- HELPER FUNCTIONS --------------------

def _get_invitation(guest):
    """Return the guest's invitation, if available."""
    return guest.invitations[0] if guest.invitations else None


def _get_guest_status(guest):
    """Return invitation and RSVP statuses with defaults."""

    invitation = _get_invitation(guest)

    invitation_status = (
        invitation.invitation_status if invitation else "Not Sent"
    )

    rsvp_status = (
        invitation.rsvp_status if invitation else "Pending"
    )

    if invitation_status not in INVITATION_STATUSES:
        invitation_status = "Not Sent"

    if rsvp_status not in RSVP_STATUSES:
        rsvp_status = "Pending"

    return invitation_status, rsvp_status


# ============================================================
# SECTION 1: DASHBOARD
# ============================================================

def _render_dashboard(guests):

    st.header("Guest Dashboard")

    total_guests = len(guests)
    accepted = 0
    declined = 0
    pending = 0
    invitations_sent = 0

    # Calculate all totals from the selected wedding's guests.
    for guest in guests:

        invitation_status, rsvp_status = _get_guest_status(guest)

        if rsvp_status == "Accepted":
            accepted += 1

        elif rsvp_status == "Declined":
            declined += 1

        else:
            pending += 1

        if invitation_status == "Sent":
            invitations_sent += 1

    # Display compact metric cards.
    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total Guests", total_guests)
    col2.metric("Accepted", accepted)
    col3.metric("Declined", declined)
    col4.metric("Pending", pending)
    col5.metric("Invitations Sent", invitations_sent)

    # Invitation progress.
    percentage = (
        invitations_sent / total_guests
        if total_guests else 0
    )

    st.subheader("Invitation Progress")

    st.progress(percentage)

    st.caption(
        f"{invitations_sent} of {total_guests} invitations "
        f"marked as sent ({round(percentage * 100)}%)."
    )


# ============================================================
# SECTION 2: ANALYTICS
# ============================================================

def _render_analytics(guests):

    st.header("Guest Analytics")

    if not guests:
        st.info("Add guests to see analytics.")
        return

    category_counts = {}
    food_counts = {}

    # Count guests by category and food preference.
    for guest in guests:

        category = guest.category or "General"
        food = guest.food_preference or "Standard"

        category_counts[category] = (
            category_counts.get(category, 0) + 1
        )

        food_counts[food] = (
            food_counts.get(food, 0) + 1
        )

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Guests by Category")

        category_data = pd.DataFrame({
            "Category": list(category_counts.keys()),
            "Guests": list(category_counts.values()),
        })

        st.bar_chart(
            category_data,
            x="Category",
            y="Guests",
        )

    with col2:

        st.subheader("Food Preferences")

        food_data = pd.DataFrame({
            "Food Preference": list(food_counts.keys()),
            "Guests": list(food_counts.values()),
        })

        st.bar_chart(
            food_data,
            x="Food Preference",
            y="Guests",
        )


# ============================================================
# SECTION 3: REMINDERS
# ============================================================

def _render_reminders(guests):

    st.header("Pending RSVP Reminders")

    # Find guests who have not responded.
    pending_guests = [
        guest
        for guest in guests
        if _get_guest_status(guest)[1] == "Pending"
    ]

    st.caption(
        f"{len(pending_guests)} guest(s) have not responded."
    )

    if not pending_guests:
        st.success("There are no pending RSVP responses.")
        return

    # Prepare a reminder for each pending guest.
    for guest in pending_guests:

        with st.container(border=True):

            st.subheader(guest.name)

            st.caption(f"Email: {guest.email or 'Not provided'}")
            st.caption(f"Phone: {guest.phone or 'Not provided'}")

            reminder_message = (
                f"Hi {guest.name}, we hope you are doing well! "
                "Please let us know whether you will be joining us "
                "for the wedding. Thank you!"
            )

            st.text_area(
                "Reminder Message",
                value=reminder_message,
                key=f"reminder_message_{guest.id}",
                height=100,
            )

            st.caption(
                "This message is prepared for you to send manually."
            )
