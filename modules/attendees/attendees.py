# ============================================================
# MODULE 4: GUEST & INVITATION MANAGEMENT
#
# Guests      - Add, search, and delete guests
# Invitations - View and update invitation status
# RSVP        - View and update guest responses
#
# Dashboard, Analytics, and Reminders are in guest_insights.py.
# Database operations remain in services/guest_service.py.
# ============================================================

import streamlit as st

from services.guest_service import (
    get_weddings,
    get_guests,
    add_guest,
    update_invitation,
    delete_guest,
)

from modules.attendees.guest_insights import (
    _render_dashboard,
    _render_analytics,
    _render_reminders,
)


# -------------------- CONSTANTS --------------------

CATEGORIES = [
    "Family", "Friends", "Relatives", "Colleagues", "General"
]

FOOD_PREFERENCES = [
    "Veg", "Non-Veg", "Vegan", "Jain", "Standard"
]

INVITATION_STATUSES = ["Not Sent", "Sent"]

RSVP_STATUSES = ["Pending", "Accepted", "Declined"]


# -------------------- HELPER FUNCTIONS --------------------

def _get_invitation(guest):
    """Return the guest's invitation, if available."""
    return guest.invitations[0] if guest.invitations else None


def _get_guest_status(guest):
    """Return invitation and RSVP statuses."""
    invitation = _get_invitation(guest)

    invitation_status = (
        invitation.invitation_status if invitation else "Not Sent"
    )

    rsvp_status = (
        invitation.rsvp_status if invitation else "Pending"
    )

    return invitation_status, rsvp_status


def _select_index(options, value):
    """Find the index of the current status."""
    return options.index(value) if value in options else 0


# -------------------- WEDDING SELECTION --------------------

def _load_weddings():
    """Load wedding profiles and select a wedding."""

    try:
        weddings = get_weddings()
    except Exception as error:
        st.error(f"Could not load weddings: {error}")
        return None

    if not weddings:
        st.warning("Create a wedding profile before adding guests.")
        return None

    wedding_options = {
        wedding.id: (
            f"{wedding.bride_name} & {wedding.groom_name} "
            f"- {wedding.wedding_date}"
        )
        for wedding in weddings
    }

    wedding_ids = list(wedding_options.keys())
    saved_id = st.session_state.get("wedding_id")

    if saved_id not in wedding_options:
        saved_id = wedding_ids[0]

    wedding_id = st.selectbox(
        "Select Wedding",
        options=wedding_ids,
        index=wedding_ids.index(saved_id),
        format_func=lambda item: wedding_options[item],
        key="attendees_wedding_selector",
    )

    st.session_state["wedding_id"] = wedding_id
    return wedding_id


# ============================================================
# SECTION 1: GUESTS
# ============================================================

def _render_guests(wedding_id, guests):

    st.header("Guests")

    with st.expander("Add a Guest", expanded=False):

        with st.form("add_guest_form", clear_on_submit=True):

            name = st.text_input("Guest Name *")
            phone = st.text_input("Phone Number")
            email = st.text_input("Email")

            category = st.selectbox("Category", CATEGORIES)

            food_preference = st.selectbox(
                "Food Preference",
                FOOD_PREFERENCES,
            )

            submitted = st.form_submit_button("Add Guest")

        if submitted:

            if not name.strip():
                st.error("Please enter the guest's name.")

            else:
                try:
                    add_guest(
                        wedding_id=wedding_id,
                        name=name.strip(),
                        phone=phone.strip() or None,
                        email=email.strip() or None,
                        category=category,
                        food_preference=food_preference,
                        invitation_status="Not Sent",
                        rsvp_status="Pending",
                    )

                    st.success(f"{name} added successfully.")
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not add guest: {error}")

    st.divider()

    # Search guests by name, phone, or email.
    search_text = st.text_input(
        "Search Guests",
        placeholder="Search by name, phone, or email",
        key="guest_search",
    ).lower().strip()

    category_filter = st.selectbox(
        "Filter by Category",
        ["All"] + CATEGORIES,
        key="guest_category_filter",
    )

    filtered_guests = []

    for guest in guests:

        matches_search = (
            not search_text
            or search_text in (guest.name or "").lower()
            or search_text in (guest.phone or "").lower()
            or search_text in (guest.email or "").lower()
        )

        matches_category = (
            category_filter == "All"
            or (guest.category or "General") == category_filter
        )

        if matches_search and matches_category:
            filtered_guests.append(guest)

    st.caption(f"Showing {len(filtered_guests)} guest(s)")

    if not filtered_guests:
        st.info("No guests found.")

    for guest in filtered_guests:

        with st.expander(guest.name):

            st.write(f"Phone: {guest.phone or '-'}")
            st.write(f"Email: {guest.email or '-'}")
            st.write(f"Category: {guest.category or 'General'}")
            st.write(
                f"Food Preference: {guest.food_preference or 'Standard'}"
            )

            if st.button(
                "Delete Guest",
                key=f"delete_guest_{guest.id}",
            ):

                try:
                    deleted = delete_guest(guest.id, wedding_id)

                    if deleted:
                        st.success("Guest deleted successfully.")
                        st.rerun()
                    else:
                        st.error("Guest not found.")

                except Exception as error:
                    st.error(f"Could not delete guest: {error}")


# ============================================================
# SECTION 2: INVITATIONS
# ============================================================

def _render_invitations(wedding_id, guests):

    st.header("Invitation Tracking")

    if not guests:
        st.info("Add guests before managing invitations.")
        return

    for guest in guests:

        invitation_status, rsvp_status = _get_guest_status(guest)

        with st.container(border=True):

            st.subheader(guest.name)

            new_status = st.selectbox(
                "Invitation Status",
                INVITATION_STATUSES,
                index=_select_index(
                    INVITATION_STATUSES,
                    invitation_status,
                ),
                key=f"invitation_{guest.id}",
            )

            if st.button(
                "Save Invitation Status",
                key=f"save_invitation_{guest.id}",
            ):

                try:
                    updated = update_invitation(
                        guest_id=guest.id,
                        wedding_id=wedding_id,
                        invitation_status=new_status,
                        rsvp_status=rsvp_status,
                    )

                    if updated:
                        st.success("Invitation status updated.")
                        st.rerun()
                    else:
                        st.error("Guest not found.")

                except Exception as error:
                    st.error(f"Could not update invitation: {error}")


# ============================================================
# SECTION 3: RSVP
# ============================================================

def _render_rsvp(wedding_id, guests):

    st.header("RSVP Responses")

    if not guests:
        st.info("Add guests before managing RSVP.")
        return

    for guest in guests:

        invitation_status, rsvp_status = _get_guest_status(guest)

        with st.container(border=True):

            st.subheader(guest.name)
            st.write(f"Current Response: **{rsvp_status}**")

            new_status = st.selectbox(
                "RSVP Response",
                RSVP_STATUSES,
                index=_select_index(RSVP_STATUSES, rsvp_status),
                key=f"rsvp_{guest.id}",
            )

            if st.button(
                "Save RSVP Response",
                key=f"save_rsvp_{guest.id}",
            ):

                try:
                    updated = update_invitation(
                        guest_id=guest.id,
                        wedding_id=wedding_id,
                        invitation_status=invitation_status,
                        rsvp_status=new_status,
                    )

                    if updated:
                        st.success("RSVP response updated.")
                        st.rerun()
                    else:
                        st.error("Guest not found.")

                except Exception as error:
                    st.error(f"Could not update RSVP: {error}")


# ============================================================
# MAIN PAGE
# Display only the selected Module 4 feature.
# ============================================================

def render_attendees_page():

    st.title("Guest & Invitation Management")

    wedding_id = _load_weddings()

    if wedding_id is None:
        return

    try:
        guests = get_guests(wedding_id)
    except Exception as error:
        st.error(f"Could not load guests: {error}")
        return

    # Module 4 sidebar navigation.
    section = st.sidebar.radio(
        "Guest Management",
        [
            "Guests",
            "Invitations",
            "RSVP",
            "Dashboard",
            "Analytics",
            "Reminders",
        ],
        key="module4_navigation",
    )

    # Show only the selected feature.
    if section == "Guests":
        _render_guests(wedding_id, guests)

    elif section == "Invitations":
        _render_invitations(wedding_id, guests)

    elif section == "RSVP":
        _render_rsvp(wedding_id, guests)

    elif section == "Dashboard":
        _render_dashboard(guests)

    elif section == "Analytics":
        _render_analytics(guests)

    elif section == "Reminders":
        _render_reminders(guests)


if __name__ == "__main__":
    render_attendees_page()
