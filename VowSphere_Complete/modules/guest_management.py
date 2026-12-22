
import streamlit as st

from services.guest_service import (
    get_guests,
    add_guest,
    update_invitation,
    delete_guest,
)

from modules.wedding_profile import get_wedding_profile


def render_guest_management(user):

    st.title("Guest Management")
    st.write("Manage your guest list and track invitations and RSVPs.")

    # Show success message after a successful addition.
    success_message = st.session_state.pop(
        "guest_success_message",
        None,
    )

    if success_message:
        st.success(success_message)

    profile = get_wedding_profile(user["id"])

    if not profile:
        st.warning("Create your Wedding Profile before adding guests.")
        return

    wedding_id = profile.id

    guests = get_guests(wedding_id)

    total = len(guests)

    accepted = sum(
        1 for guest in guests
        if guest.invitations
        and guest.invitations[0].rsvp_status == "Accepted"
    )

    declined = sum(
        1 for guest in guests
        if guest.invitations
        and guest.invitations[0].rsvp_status == "Declined"
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Total guests", total)
    c2.metric("Accepted", accepted)
    c3.metric("Declined", declined)

    add_tab, list_tab, manage_tab = st.tabs(
        ["Add Guest", "Guest List", "Update RSVP"]
    )

    # =====================================================
    # ADD GUEST
    # =====================================================

    with add_tab:

        st.subheader("Add a New Guest")
        st.caption("Enter the guest's details below.")

        with st.form("add_guest_form"):

            name = st.text_input("Guest name")

            phone = st.text_input("Phone number")

            email = st.text_input("Email address")

            category = st.selectbox(
                "Guest category",
                ["Family", "Friends", "Colleagues", "General"],
            )

            food = st.selectbox(
                "Food preference",
                ["Standard", "Vegetarian", "Vegan", "Other"],
            )

            invitation = st.selectbox(
                "Invitation status",
                ["Not Sent", "Sent"],
            )

            rsvp = st.selectbox(
                "RSVP status",
                ["Pending", "Accepted", "Declined"],
            )

            submitted = st.form_submit_button(
                "Add Guest",
                width="stretch",
            )

        if submitted:

            try:

                if not name.strip():
                    st.warning("Please enter the guest's name.")

                else:

                    add_guest(
                        wedding_id,
                        name,
                        phone,
                        email,
                        category,
                        food,
                        invitation,
                        rsvp,
                    )

                    st.session_state["guest_success_message"] = (
                        f"{name.strip()} has been added successfully!"
                    )

                    st.rerun()

            except ValueError as error:

                st.error(str(error))

            except Exception as error:

                st.error(f"Unable to add guest: {error}")

    # =====================================================
    # GUEST LIST
    # =====================================================

    with list_tab:

        st.subheader("Your Guest List")

        if guests:

            rows = []

            for guest in guests:

                invitation_record = (
                    guest.invitations[0]
                    if guest.invitations
                    else None
                )

                rows.append({
                    "Name": guest.name,
                    "Phone": guest.phone or "",
                    "Email": guest.email or "",
                    "Category": guest.category or "",
                    "Food": guest.food_preference or "",
                    "Invitation": (
                        invitation_record.invitation_status
                        if invitation_record
                        else "Not Sent"
                    ),
                    "RSVP": (
                        invitation_record.rsvp_status
                        if invitation_record
                        else "Pending"
                    ),
                })

            st.dataframe(
                rows,
                width="stretch",
                hide_index=True,
            )

        else:

            st.info("No guests added yet.")

    # =====================================================
    # UPDATE RSVP AND DELETE GUEST
    # =====================================================

    with manage_tab:

        st.subheader("Manage Guest Details")

        if not guests:

            st.info("Add guests before managing their RSVPs.")

        else:

            guest_options = {
                f"{guest.name} (ID: {guest.id})": guest
                for guest in guests
            }

            selected_label = st.selectbox(
                "Select guest",
                list(guest_options.keys()),
            )

            selected_guest = guest_options[selected_label]

            current_invitation = (
                selected_guest.invitations[0]
                if selected_guest.invitations
                else None
            )

            invitation_options = ["Not Sent", "Sent"]

            rsvp_options = [
                "Pending",
                "Accepted",
                "Declined",
            ]

            current_invitation_status = (
                current_invitation.invitation_status
                if current_invitation
                else "Not Sent"
            )

            current_rsvp_status = (
                current_invitation.rsvp_status
                if current_invitation
                else "Pending"
            )

            invitation_status = st.selectbox(
                "Invitation status",
                invitation_options,
                index=invitation_options.index(
                    current_invitation_status
                ),
            )

            rsvp_status = st.selectbox(
                "RSVP status",
                rsvp_options,
                index=rsvp_options.index(
                    current_rsvp_status
                ),
            )

            if st.button("Save Guest Status", width="stretch"):

                try:

                    updated = update_invitation(
                        selected_guest.id,
                        wedding_id,
                        invitation_status,
                        rsvp_status,
                    )

                    if updated:
                        st.success("Guest status updated successfully!")
                        st.rerun()

                    else:
                        st.error("Guest could not be found.")

                except Exception as error:

                    st.error(f"Unable to update status: {error}")

            st.divider()

            st.subheader("Remove Guest")

            st.warning(
                f"You are about to remove {selected_guest.name} "
                "and their linked invitation."
            )

            if st.button(
                "Delete Selected Guest",
                type="secondary",
                width="stretch",
            ):

                try:

                    deleted = delete_guest(
                        selected_guest.id,
                        wedding_id,
                    )

                    if deleted:
                        st.success("Guest deleted successfully!")
                        st.rerun()

                    else:
                        st.error("Guest could not be found.")

                except Exception as error:

                    st.error(f"Unable to delete guest: {error}")
