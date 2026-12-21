
from datetime import date

import streamlit as st
import pandas as pd

from database.database import SessionLocal
from database.models import Guest, Invitation, WeddingProfile
from modules.attendees.guest import get_guests


INVITATION_STATUSES = [
    "Not Sent", "Sent", "Delivered"
]

RSVP_STATUSES = [
    "Pending", "Accepted", "Declined"
]


def _check_wedding(db, user_id, wedding_id):

    return db.query(WeddingProfile).filter_by(
        id=wedding_id,
        user_id=user_id
    ).first()


def create_invitation(user_id, wedding_id, guest_id,
                      invitation_status="Not Sent"):

    db = SessionLocal()

    try:

        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found."

        guest = db.query(Guest).filter_by(
            id=guest_id,
            wedding_id=wedding_id
        ).first()

        if not guest:
            return False, "Guest not found."

        existing = db.query(Invitation).filter_by(
            guest_id=guest_id
        ).first()

        if existing:
            return False, "Invitation already exists."

        invitation = Invitation(
            guest_id=guest_id,
            invitation_status=invitation_status,
            rsvp_status="Pending"
        )

        db.add(invitation)
        db.commit()

        return True, "Invitation created successfully."

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def get_invitations(user_id, wedding_id):

    db = SessionLocal()

    try:

        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found."

        records = db.query(
            Invitation, Guest
        ).join(
            Guest, Invitation.guest_id == Guest.id
        ).filter(
            Guest.wedding_id == wedding_id
        ).all()

        result = []

        for invitation, guest in records:

            result.append({
                "id": invitation.id,
                "guest_id": guest.id,
                "guest_name": guest.name,
                "invitation_status": invitation.invitation_status,
                "rsvp_status": invitation.rsvp_status,
                "response_date": invitation.response_date
            })

        return True, result

    except Exception as e:
        return False, str(e)

    finally:
        db.close()


def update_invitation(user_id, wedding_id, invitation_id,
                      invitation_status=None,
                      rsvp_status=None):

    db = SessionLocal()

    try:

        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found."

        invitation = db.query(Invitation).join(
            Guest, Invitation.guest_id == Guest.id
        ).filter(
            Invitation.id == invitation_id,
            Guest.wedding_id == wedding_id
        ).first()

        if not invitation:
            return False, "Invitation not found."

        if invitation_status is not None:
            if invitation_status not in INVITATION_STATUSES:
                return False, "Invalid invitation status."
            invitation.invitation_status = invitation_status

        if rsvp_status is not None:
            if rsvp_status not in RSVP_STATUSES:
                return False, "Invalid RSVP status."

            invitation.rsvp_status = rsvp_status

            invitation.response_date = (
                date.today()
                if rsvp_status != "Pending"
                else None
            )

        db.commit()

        return True, "Invitation updated successfully."

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def delete_invitation(user_id, wedding_id, invitation_id):

    db = SessionLocal()

    try:

        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found."

        invitation = db.query(Invitation).join(
            Guest, Invitation.guest_id == Guest.id
        ).filter(
            Invitation.id == invitation_id,
            Guest.wedding_id == wedding_id
        ).first()

        if not invitation:
            return False, "Invitation not found."

        db.delete(invitation)
        db.commit()

        return True, "Invitation deleted successfully."

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def render_invitation_management(user_id, wedding_id):

    st.subheader("💌 Invitation Management")

    success, guests = get_guests(user_id, wedding_id)

    if not success:
        st.error(guests)
        return

    if not guests:
        st.info("Add guests before creating invitations.")
        return

    guest_options = {
        f'{g["name"]} (ID: {g["id"]})': g["id"]
        for g in guests
    }

    with st.form("create_invitation_form"):

        selected_guest = st.selectbox(
            "Select Guest",
            list(guest_options.keys())
        )

        status = st.selectbox(
            "Invitation Status",
            INVITATION_STATUSES
        )

        submit = st.form_submit_button("Create Invitation")

        if submit:

            success, message = create_invitation(
                user_id,
                wedding_id,
                guest_options[selected_guest],
                status
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.divider()

    success, invitations = get_invitations(
        user_id, wedding_id
    )

    if not success:
        st.error(invitations)
        return

    if not invitations:
        st.info("No invitations created yet.")
        return

    st.dataframe(
        pd.DataFrame(invitations),
        use_container_width=True,
        hide_index=True
    )

    options = {
        f'{i["guest_name"]} (ID: {i["id"]})': i
        for i in invitations
    }

    selected = st.selectbox(
        "Select Invitation to Update",
        list(options.keys())
    )

    invitation = options[selected]

    with st.form("update_invitation_form"):

        status = st.selectbox(
            "Invitation Status",
            INVITATION_STATUSES,
            index=INVITATION_STATUSES.index(
                invitation["invitation_status"]
            )
        )

        rsvp = st.selectbox(
            "RSVP Status",
            RSVP_STATUSES,
            index=RSVP_STATUSES.index(
                invitation["rsvp_status"]
            )
        )

        update = st.form_submit_button("Update Invitation")

        if update:

            success, message = update_invitation(
                user_id,
                wedding_id,
                invitation["id"],
                status,
                rsvp
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.divider()

    accepted = sum(
        i["rsvp_status"] == "Accepted"
        for i in invitations
    )

    declined = sum(
        i["rsvp_status"] == "Declined"
        for i in invitations
    )

    pending = sum(
        i["rsvp_status"] == "Pending"
        for i in invitations
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Accepted", accepted)
    col2.metric("Declined", declined)
    col3.metric("Pending", pending)

    st.bar_chart(
        pd.DataFrame(
            {"Guests": [accepted, declined, pending]},
            index=["Accepted", "Declined", "Pending"]
        )
    )
