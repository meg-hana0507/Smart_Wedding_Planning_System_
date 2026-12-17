from datetime import date

from database.initialize_db import SessionLocal
from database.models import Invitation, Guest, WeddingProfile


INVITATION_STATUSES = ["Not Sent", "Sent"]

RSVP_STATUSES = ["Pending", "Accepted", "Declined"]

 
# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def _get_owned_guest(db, user_id, wedding_id, guest_id):
    """Verify that the guest belongs to the user's wedding."""

    return (
        db.query(Guest)
        .join(WeddingProfile, Guest.wedding_id == WeddingProfile.id)
        .filter(
            Guest.id == guest_id,
            Guest.wedding_id == wedding_id,
            WeddingProfile.user_id == user_id
        )
        .first()
    )


def _invitation_to_dict(invitation):
    return {
        "id": invitation.id,
        "guest_id": invitation.guest_id,
        "invitation_status": invitation.invitation_status,
        "rsvp_status": invitation.rsvp_status,
        "response_date": invitation.response_date
    }


# --------------------------------------------------
# 1. CREATE INVITATION RECORD
# --------------------------------------------------

def create_invitation(user_id, wedding_id, guest_id):

    db = SessionLocal()

    try:
        guest = _get_owned_guest(
            db, user_id, wedding_id, guest_id
        )

        if not guest:
            return False, "Guest not found or access denied"

        existing = db.query(Invitation).filter_by(
            guest_id=guest_id
        ).first()

        if existing:
            return False, "An invitation already exists for this guest"

        invitation = Invitation(
            guest_id=guest_id,
            invitation_status="Not Sent",
            rsvp_status="Pending"
        )

        db.add(invitation)
        db.commit()
        db.refresh(invitation)

        return True, {
            "message": "Invitation record created successfully",
            "invitation": _invitation_to_dict(invitation)
        }

    except Exception:
        db.rollback()
        return False, "Unable to create invitation"

    finally:
        db.close()


# --------------------------------------------------
# 2. UPDATE INVITATION STATUS
# --------------------------------------------------

def update_invitation_status(
    user_id, wedding_id, guest_id, status
):

    if status not in INVITATION_STATUSES:
        return False, "Invalid invitation status"

    db = SessionLocal()

    try:
        guest = _get_owned_guest(
            db, user_id, wedding_id, guest_id
        )

        if not guest:
            return False, "Guest not found or access denied"

        invitation = db.query(Invitation).filter_by(
            guest_id=guest_id
        ).first()

        if not invitation:
            return False, "Invitation record not found"

        invitation.invitation_status = status

        db.commit()

        return True, f"Invitation status updated to {status}"

    except Exception:
        db.rollback()
        return False, "Unable to update invitation status"

    finally:
        db.close()


# --------------------------------------------------
# 3. UPDATE RSVP RESPONSE
# --------------------------------------------------

def update_rsvp_status(
    user_id, wedding_id, guest_id, status
):

    if status not in RSVP_STATUSES:
        return False, "Invalid RSVP status"

    db = SessionLocal()

    try:
        guest = _get_owned_guest(
            db, user_id, wedding_id, guest_id
        )

        if not guest:
            return False, "Guest not found or access denied"

        invitation = db.query(Invitation).filter_by(
            guest_id=guest_id
        ).first()

        if not invitation:
            return False, "Invitation record not found"

        invitation.rsvp_status = status

        if status in ["Accepted", "Declined"]:
            invitation.response_date = date.today()
        else:
            invitation.response_date = None

        db.commit()

        return True, f"RSVP updated to {status}"

    except Exception:
        db.rollback()
        return False, "Unable to update RSVP"

    finally:
        db.close()


# --------------------------------------------------
# 4. VIEW ONE GUEST'S INVITATION
# --------------------------------------------------

def get_invitation(user_id, wedding_id, guest_id):

    db = SessionLocal()

    try:
        guest = _get_owned_guest(
            db, user_id, wedding_id, guest_id
        )

        if not guest:
            return False, "Guest not found or access denied"

        invitation = db.query(Invitation).filter_by(
            guest_id=guest_id
        ).first()

        if not invitation:
            return False, "Invitation not found"

        return True, _invitation_to_dict(invitation)

    finally:
        db.close()


# --------------------------------------------------
# 5. VIEW ALL WEDDING INVITATIONS
# --------------------------------------------------

def get_all_invitations(user_id, wedding_id):

    db = SessionLocal()

    try:
        wedding = db.query(WeddingProfile).filter_by(
            id=wedding_id,
            user_id=user_id
        ).first()

        if not wedding:
            return False, "Wedding not found or access denied"

        invitations = (
            db.query(Invitation)
            .join(Guest, Invitation.guest_id == Guest.id)
            .filter(Guest.wedding_id == wedding_id)
            .order_by(Invitation.id)
            .all()
        )

        return True, [
            _invitation_to_dict(invitation)
            for invitation in invitations
        ]

    finally:
        db.close()


# --------------------------------------------------
# 6. RSVP STATISTICS
# --------------------------------------------------

def get_rsvp_summary(user_id, wedding_id):

    db = SessionLocal()

    try:
        wedding = db.query(WeddingProfile).filter_by(
            id=wedding_id,
            user_id=user_id
        ).first()

        if not wedding:
            return False, "Wedding not found or access denied"

        invitations = (
            db.query(Invitation)
            .join(Guest, Invitation.guest_id == Guest.id)
            .filter(Guest.wedding_id == wedding_id)
            .all()
        )

        summary = {
            "total_invitations": len(invitations),
            "accepted": 0,
            "declined": 0,
            "pending": 0,
            "sent": 0,
            "not_sent": 0
        }

        for invitation in invitations:

            if invitation.rsvp_status == "Accepted":
                summary["accepted"] += 1

            elif invitation.rsvp_status == "Declined":
                summary["declined"] += 1

            elif invitation.rsvp_status == "Pending":
                summary["pending"] += 1

            if invitation.invitation_status == "Sent":
                summary["sent"] += 1

            elif invitation.invitation_status == "Not Sent":
                summary["not_sent"] += 1

        return True, summary

    finally:
        db.close()
