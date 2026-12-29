
import csv
import io
import streamlit as st
import pandas as pd

from sqlalchemy import or_
from database.database import SessionLocal
from database.models import Guest, Invitation, WeddingProfile

GUEST_CATEGORIES = [
    "Family", "Friends", "Relatives",
    "Colleagues", "VIP", "General"
]

FOOD_PREFERENCES = [
    "Veg", "Non-Veg", "Vegan",
    "Jain", "Other", "Standard"
]


def _check_wedding(db, user_id, wedding_id):
    return db.query(WeddingProfile).filter_by(
        id=wedding_id,
        user_id=user_id
    ).first()


def _guest_dict(guest):
    return {
        "id": guest.id,
        "wedding_id": guest.wedding_id,
        "name": guest.name,
        "phone": guest.phone,
        "email": guest.email,
        "category": guest.category,
        "food_preference": guest.food_preference
    }


def add_guest(user_id, wedding_id, name, phone=None,
              email=None, category="General",
              food_preference="Standard"):

    if not name or not name.strip():
        return False, "Guest name is required."

    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found."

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

        return True, "Guest added successfully."

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def get_guests(user_id, wedding_id):

    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found."

        guests = db.query(Guest).filter_by(
            wedding_id=wedding_id
        ).order_by(Guest.name).all()

        return True, [_guest_dict(g) for g in guests]

    except Exception as e:
        return False, str(e)

    finally:
        db.close()


def update_guest(user_id, wedding_id, guest_id,
                 name, phone, email, category,
                 food_preference):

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

        guest.name = name.strip()
        guest.phone = phone.strip() or None
        guest.email = email.strip() or None
        guest.category = category
        guest.food_preference = food_preference

        db.commit()

        return True, "Guest updated successfully."

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def delete_guest(user_id, wedding_id, guest_id):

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

        db.query(Invitation).filter_by(
            guest_id=guest_id
        ).delete(synchronize_session=False)

        db.delete(guest)
        db.commit()

        return True, "Guest deleted successfully."

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def search_guests(user_id, wedding_id, keyword):

    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found."

        term = f"%{keyword.strip()}%"

        guests = db.query(Guest).filter(
            Guest.wedding_id == wedding_id,
            or_(
                Guest.name.ilike(term),
                Guest.phone.ilike(term),
                Guest.email.ilike(term),
                Guest.category.ilike(term)
            )
        ).all()

        return True, [_guest_dict(g) for g in guests]

    except Exception as e:
        return False, str(e)

    finally:
        db.close()


def import_guests_csv(user_id, wedding_id, csv_content):

    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found."

        reader = csv.DictReader(io.StringIO(csv_content))

        if not reader.fieldnames or "name" not in [
            h.strip().lower() for h in reader.fieldnames
        ]:
            return False, "CSV must contain a name column."

        added = 0
        skipped = 0

        for row in reader:

            data = {
                (k or "").strip().lower(): (v or "").strip()
                for k, v in row.items()
            }

            name = data.get("name", "")
            category = data.get("category") or "General"
            food = data.get("food_preference") or "Standard"

            if (
                not name
                or category not in GUEST_CATEGORIES
                or food not in FOOD_PREFERENCES
            ):
                skipped += 1
                continue

            guest = Guest(
                wedding_id=wedding_id,
                name=name,
                phone=data.get("phone") or None,
                email=data.get("email") or None,
                category=category,
                food_preference=food
            )

            db.add(guest)
            added += 1

        db.commit()

        return True, {
            "imported": added,
            "skipped": skipped
        }

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def export_guests_csv(user_id, wedding_id):

    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found."

        guests = db.query(Guest).filter_by(
            wedding_id=wedding_id
        ).all()

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow([
            "id", "name", "phone", "email",
            "category", "food_preference"
        ])

        for g in guests:
            writer.writerow([
                g.id, g.name, g.phone,
                g.email, g.category, g.food_preference
            ])

        return True, output.getvalue()

    except Exception as e:
        return False, str(e)

    finally:
        db.close()


def render_guest_management(user_id, wedding_id):

    st.subheader("👥 Guest Management")

    success, guests = get_guests(user_id, wedding_id)

    if not success:
        st.error(guests)
        return

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Guests", len(guests))
    col2.metric(
        "Family",
        sum(g["category"] == "Family" for g in guests)
    )
    col3.metric(
        "Friends",
        sum(g["category"] == "Friends" for g in guests)
    )

    with st.expander("➕ Add New Guest"):

        with st.form("add_guest_form"):

            name = st.text_input("Guest Name")
            phone = st.text_input("Phone")
            email = st.text_input("Email")

            category = st.selectbox(
                "Category", GUEST_CATEGORIES
            )

            food = st.selectbox(
                "Food Preference", FOOD_PREFERENCES
            )

            submit = st.form_submit_button("Add Guest")

            if submit:

                success, message = add_guest(
                    user_id, wedding_id,
                    name, phone, email,
                    category, food
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

    st.divider()

    st.subheader("Guest Directory")

    search = st.text_input("Search Guest")

    if search:
        success, guests = search_guests(
            user_id, wedding_id, search
        )

    if success and guests:

        st.dataframe(
            pd.DataFrame(guests),
            use_container_width=True,
            hide_index=True
        )

    elif success:
        st.info("No guests found.")

    success, all_guests = get_guests(user_id, wedding_id)

    if success and all_guests:

        options = {
            f'{g["name"]} (ID: {g["id"]})': g
            for g in all_guests
        }

        selected = st.selectbox(
            "Select Guest",
            list(options.keys())
        )

        guest = options[selected]

        with st.form("edit_guest_form"):

            name = st.text_input("Name", guest["name"])
            phone = st.text_input("Phone", guest["phone"] or "")
            email = st.text_input("Email", guest["email"] or "")

            category = st.selectbox(
                "Category",
                GUEST_CATEGORIES,
                index=GUEST_CATEGORIES.index(guest["category"])
                if guest["category"] in GUEST_CATEGORIES else 0
            )

            food = st.selectbox(
                "Food Preference",
                FOOD_PREFERENCES,
                index=FOOD_PREFERENCES.index(guest["food_preference"])
                if guest["food_preference"] in FOOD_PREFERENCES else 0
            )

            update = st.form_submit_button("Update Guest")

            if update:

                success, message = update_guest(
                    user_id, wedding_id,
                    guest["id"], name,
                    phone, email, category, food
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

        if st.button("Delete Guest"):

            success, message = delete_guest(
                user_id, wedding_id, guest["id"]
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)
