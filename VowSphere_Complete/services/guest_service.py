
from datetime import date

from sqlalchemy.orm import selectinload

from database.connection import SessionLocal
from database.models import Guest, Invitation, WeddingProfile


INVITATION_STATUSES = ("Not Sent", "Sent")
RSVP_STATUSES = ("Pending", "Accepted", "Declined")


def _normalize_name(name):
    return " ".join((name or "").strip().lower().split())


def _normalize_email(email):
    return (email or "").strip().lower()


def _normalize_phone(phone):
    return "".join(char for char in (phone or "") if char.isdigit())


def _check_duplicate_guest(db, wedding_id, name, phone, email):
    """Check whether the guest already exists in this wedding."""

    guests = (
        db.query(Guest)
        .filter(Guest.wedding_id == wedding_id)
        .all()
    )

    new_email = _normalize_email(email)
    new_phone = _normalize_phone(phone)
    new_name = _normalize_name(name)

    for existing in guests:
        existing_email = _normalize_email(existing.email)
        existing_phone = _normalize_phone(existing.phone)
        existing_name = _normalize_name(existing.name)

        if new_email and existing_email == new_email:
            raise ValueError(
                "A guest with this email address is already on your guest list."
            )

        if new_phone and existing_phone == new_phone:
            raise ValueError(
                "A guest with this phone number is already on your guest list."
            )

        # Check the name when neither guest has contact details.
        if (
            not new_email
            and not new_phone
            and not existing_email
            and not existing_phone
            and new_name == existing_name
        ):
            raise ValueError(
                "A guest with this name and no contact details is already on your guest list."
            )


def _get_or_create_invitation(db, guest_id):
    """Return the guest's invitation, creating a default one if needed."""

    invitation = (
        db.query(Invitation)
        .filter(Invitation.guest_id == guest_id)
        .first()
    )

    if invitation is None:
        invitation = Invitation(
            guest_id=guest_id,
            invitation_status="Not Sent",
            rsvp_status="Pending",
            response_date=None,
        )
        db.add(invitation)
        db.flush()

    return invitation


def _set_statuses(invitation, invitation_status, rsvp_status):
    """Validate and save invitation and RSVP statuses."""

    if invitation_status not in INVITATION_STATUSES:
        raise ValueError("Invalid invitation status.")

    if rsvp_status not in RSVP_STATUSES:
        raise ValueError("Invalid RSVP status.")

    invitation.invitation_status = invitation_status
    invitation.rsvp_status = rsvp_status
    invitation.response_date = (
        date.today()
        if rsvp_status in ("Accepted", "Declined")
        else None
    )


def get_guests(wedding_id):
    """Get guests for one wedding, including their invitation records."""

    db = SessionLocal()
    try:
        return (
            db.query(Guest)
            .options(selectinload(Guest.invitations))
            .filter(Guest.wedding_id == wedding_id)
            .order_by(Guest.name)
            .all()
        )
    finally:
        db.close()


def add_guest(
    wedding_id,
    name,
    phone=None,
    email=None,
    category="General",
    food_preference="Standard",
    invitation_status="Not Sent",
    rsvp_status="Pending",
):
    """Add a guest after checking for duplicates."""

    if not name or not name.strip():
        raise ValueError("Guest name is required.")

    if invitation_status not in INVITATION_STATUSES:
        raise ValueError("Invalid invitation status.")

    if rsvp_status not in RSVP_STATUSES:
        raise ValueError("Invalid RSVP status.")

    db = SessionLocal()

    try:
        # Prevent duplicate guests within the same wedding.
        _check_duplicate_guest(
            db,
            wedding_id,
            name,
            phone,
            email,
        )

        guest = Guest(
            wedding_id=wedding_id,
            name=name.strip(),
            phone=phone.strip() if phone else None,
            email=email.strip() if email else None,
            category=category,
            food_preference=food_preference,
        )

        db.add(guest)
        db.flush()

        invitation = Invitation(guest_id=guest.id)

        _set_statuses(
            invitation,
            invitation_status,
            rsvp_status,
        )

        db.add(invitation)
        db.commit()

        return guest.id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def update_invitation(
    guest_id,
    wedding_id,
    invitation_status,
    rsvp_status,
):
    """Update invitation and RSVP statuses for a wedding guest."""

    db = SessionLocal()

    try:
        guest = (
            db.query(Guest)
            .filter(
                Guest.id == guest_id,
                Guest.wedding_id == wedding_id,
            )
            .first()
        )

        if guest is None:
            return False

        invitation = _get_or_create_invitation(db, guest.id)

        _set_statuses(
            invitation,
            invitation_status,
            rsvp_status,
        )

        db.commit()
        return True

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def delete_guest(guest_id, wedding_id):
    """Delete a guest and all linked invitations safely."""

    db = SessionLocal()

    try:
        guest = (
            db.query(Guest)
            .filter(
                Guest.id == guest_id,
                Guest.wedding_id == wedding_id,
            )
            .first()
        )

        if guest is None:
            return False

        invitations = (
            db.query(Invitation)
            .filter(Invitation.guest_id == guest.id)
            .all()
        )

        for invitation in invitations:
            db.delete(invitation)

        db.delete(guest)

        db.commit()
        return True

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_weddings():
    """Return wedding profiles for the wedding selector."""

    db = SessionLocal()

    try:
        return (
            db.query(WeddingProfile)
            .order_by(WeddingProfile.id)
            .all()
        )

    finally:
        db.close()
