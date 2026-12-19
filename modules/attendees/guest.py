import csv
import io
 

from sqlalchemy import or_

from database.initialize_db import SessionLocal
from database.models import Guest, WeddingProfile


# Allowed guest categories and food preferences
GUEST_CATEGORIES = [
    "Family",
    "Friends",
    "Relatives",
    "Colleagues",
    "VIP",
    "General"
]

FOOD_PREFERENCES = [
    "Veg",
    "Non-Veg",
    "Vegan",
    "Jain",
    "Other",
    "Standard"
]


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def _get_owned_wedding(db, user_id, wedding_id):
    """Check whether the wedding belongs to the logged-in user."""

    return db.query(WeddingProfile).filter_by(
        id=wedding_id,
        user_id=user_id
    ).first()


def _guest_to_dict(guest):
    """Convert guest database record into a dictionary."""

    return {
        "id": guest.id,
        "wedding_id": guest.wedding_id,
        "name": guest.name,
        "phone": guest.phone,
        "email": guest.email,
        "category": guest.category,
        "food_preference": guest.food_preference
    }


# --------------------------------------------------
# 1. ADD GUEST
# --------------------------------------------------

def add_guest(
    user_id,
    wedding_id,
    name,
    phone=None,
    email=None,
    category="General",
    food_preference="Standard"
):
    if not name or not name.strip():
        return False, "Guest name is required"

    if category not in GUEST_CATEGORIES:
        return False, "Invalid guest category"

    if food_preference not in FOOD_PREFERENCES:
        return False, "Invalid food preference"

    db = SessionLocal()

    try:
        wedding = _get_owned_wedding(db, user_id, wedding_id)

        if not wedding:
            return False, "Wedding not found or access denied"

        guest = Guest(
            wedding_id=wedding_id,
            name=name.strip(),
            phone=phone.strip() if phone else None,
            email=email.strip() if email else None,
            category=category,
            food_preference=food_preference
        )

        db.add(guest)
        db.commit()
        db.refresh(guest)

        return True, {
            "message": "Guest added successfully",
            "guest": _guest_to_dict(guest)
        }

    except Exception:
        db.rollback()
        return False, "Unable to add guest"

    finally:
        db.close()


# --------------------------------------------------
# 2. VIEW ALL GUESTS
# --------------------------------------------------

def get_guests(user_id, wedding_id):

    db = SessionLocal()

    try:
        wedding = _get_owned_wedding(db, user_id, wedding_id)

        if not wedding:
            return False, "Wedding not found or access denied"

        guests = (
            db.query(Guest)
            .filter(Guest.wedding_id == wedding_id)
            .order_by(Guest.name)
            .all()
        )

        return True, [_guest_to_dict(g) for g in guests]

    finally:
        db.close()


# --------------------------------------------------
# 3. VIEW ONE GUEST
# --------------------------------------------------

def get_guest_by_id(user_id, wedding_id, guest_id):

    db = SessionLocal()

    try:
        wedding = _get_owned_wedding(db, user_id, wedding_id)

        if not wedding:
            return False, "Wedding not found or access denied"

        guest = db.query(Guest).filter_by(
            id=guest_id,
            wedding_id=wedding_id
        ).first()

        if not guest:
            return False, "Guest not found"

        return True, _guest_to_dict(guest)

    finally:
        db.close()


# --------------------------------------------------
# 4. UPDATE GUEST
# --------------------------------------------------

def update_guest(
    user_id,
    wedding_id,
    guest_id,
    name=None,
    phone=None,
    email=None,
    category=None,
    food_preference=None
):

    db = SessionLocal()

    try:
        wedding = _get_owned_wedding(db, user_id, wedding_id)

        if not wedding:
            return False, "Wedding not found or access denied"

        guest = db.query(Guest).filter_by(
            id=guest_id,
            wedding_id=wedding_id
        ).first()

        if not guest:
            return False, "Guest not found"

        if name is not None:
            if not name.strip():
                return False, "Guest name cannot be empty"
            guest.name = name.strip()

        if phone is not None:
            guest.phone = phone.strip() or None

        if email is not None:
            guest.email = email.strip() or None

        if category is not None:
            if category not in GUEST_CATEGORIES:
                return False, "Invalid guest category"
            guest.category = category

        if food_preference is not None:
            if food_preference not in FOOD_PREFERENCES:
                return False, "Invalid food preference"
            guest.food_preference = food_preference

        db.commit()

        return True, "Guest details updated successfully"

    except Exception:
        db.rollback()
        return False, "Unable to update guest"

    finally:
        db.close()


# --------------------------------------------------
# 5. DELETE GUEST
# --------------------------------------------------

def delete_guest(user_id, wedding_id, guest_id):

    db = SessionLocal()

    try:
        wedding = _get_owned_wedding(db, user_id, wedding_id)

        if not wedding:
            return False, "Wedding not found or access denied"

        guest = db.query(Guest).filter_by(
            id=guest_id,
            wedding_id=wedding_id
        ).first()

        if not guest:
            return False, "Guest not found"

        db.delete(guest)
        db.commit()

        return True, "Guest deleted successfully"

    except Exception:
        db.rollback()
        return False, "Unable to delete guest"

    finally:
        db.close()


# --------------------------------------------------
# 6. SEARCH GUESTS
# --------------------------------------------------

def search_guests(user_id, wedding_id, keyword):

    if not keyword or not keyword.strip():
        return False, "Enter a search keyword"

    db = SessionLocal()

    try:
        wedding = _get_owned_wedding(db, user_id, wedding_id)

        if not wedding:
            return False, "Wedding not found or access denied"

        term = f"%{keyword.strip()}%"

        guests = (
            db.query(Guest)
            .filter(
                Guest.wedding_id == wedding_id,
                or_(
                    Guest.name.ilike(term),
                    Guest.phone.ilike(term),
                    Guest.email.ilike(term),
                    Guest.category.ilike(term)
                )
            )
            .order_by(Guest.name)
            .all()
        )

        return True, [_guest_to_dict(g) for g in guests]

    finally:
        db.close()


# --------------------------------------------------
# 7. FILTER GUESTS BY CATEGORY
# --------------------------------------------------

def filter_guests_by_category(user_id, wedding_id, category):

    if category not in GUEST_CATEGORIES:
        return False, "Invalid guest category"

    db = SessionLocal()

    try:
        wedding = _get_owned_wedding(db, user_id, wedding_id)

        if not wedding:
            return False, "Wedding not found or access denied"

        guests = db.query(Guest).filter_by(
            wedding_id=wedding_id,
            category=category
        ).order_by(Guest.name).all()

        return True, [_guest_to_dict(g) for g in guests]

    finally:
        db.close()


# --------------------------------------------------
# 8. IMPORT GUESTS FROM CSV
# --------------------------------------------------

def import_guests_csv(user_id, wedding_id, csv_content):

    if not csv_content:
        return False, "CSV file is empty"

    db = SessionLocal()

    try:
        wedding = _get_owned_wedding(db, user_id, wedding_id)

        if not wedding:
            return False, "Wedding not found or access denied"

        reader = csv.DictReader(io.StringIO(csv_content))

        if not reader.fieldnames:
            return False, "CSV file has no column headers"

        headers = {
            h.strip().lower()
            for h in reader.fieldnames if h
        }

        if "name" not in headers:
            return False, "CSV must contain a name column"

        imported = 0
        skipped = 0

        for row in reader:
            data = {
                (key or "").strip().lower(): (value or "").strip()
                for key, value in row.items()
            }

            name = data.get("name", "")
            category = data.get("category") or "General"
            food_preference = (
                data.get("food_preference") or "Standard"
            )

            if (
                not name
                or category not in GUEST_CATEGORIES
                or food_preference not in FOOD_PREFERENCES
            ):
                skipped += 1
                continue

            guest = Guest(
                wedding_id=wedding_id,
                name=name,
                phone=data.get("phone") or None,
                email=data.get("email") or None,
                category=category,
                food_preference=food_preference
            )

            db.add(guest)
            imported += 1

        db.commit()

        return True, {
            "message": "Guest import completed",
            "imported": imported,
            "skipped": skipped
        }

    except Exception:
        db.rollback()
        return False, "Unable to import guests"

    finally:
        db.close()


# --------------------------------------------------
# 9. EXPORT GUESTS TO CSV
# --------------------------------------------------

def export_guests_csv(user_id, wedding_id):

    db = SessionLocal()

    try:
        wedding = _get_owned_wedding(db, user_id, wedding_id)

        if not wedding:
            return False, "Wedding not found or access denied"

        guests = (
            db.query(Guest)
            .filter(Guest.wedding_id == wedding_id)
            .order_by(Guest.name)
            .all()
        )

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow([
            "id",
            "name",
            "phone",
            "email",
            "category",
            "food_preference"
        ])

        for guest in guests:
            writer.writerow([
                guest.id,
                guest.name,
                guest.phone or "",
                guest.email or "",
                guest.category,
                guest.food_preference
            ])

        return True, output.getvalue()

    finally:
        db.close()
