from datetime import date
from database.connection import SessionLocal
from database.models import WeddingProfile


def create_wedding_profile(user_id, bride_name, groom_name,
                           wedding_date, location, total_budget):

    db = SessionLocal()

    try:
        if isinstance(wedding_date, str):
            wedding_date = date.fromisoformat(wedding_date)

        profile = WeddingProfile(
            user_id=user_id,
            bride_name=bride_name,
            groom_name=groom_name,
            wedding_date=wedding_date,
            location=location,
            total_budget=total_budget
        )

        db.add(profile)
        db.commit()
        db.refresh(profile)

        return profile

    except Exception as e:
        db.rollback()
        print("Error creating wedding profile:", e)
        return None

    finally:
        db.close()


def get_wedding_profile(user_id):

    db = SessionLocal()

    try:
        profile = db.query(WeddingProfile).filter(
            WeddingProfile.user_id == user_id
        ).first()

        return profile

    finally:
        db.close()


def update_wedding_profile(user_id, bride_name, groom_name,
                           wedding_date, location, total_budget):

    db = SessionLocal()

    try:
        if isinstance(wedding_date, str):
            wedding_date = date.fromisoformat(wedding_date)

        profile = db.query(WeddingProfile).filter(
            WeddingProfile.user_id == user_id
        ).first()

        if profile is None:
            return False

        profile.bride_name = bride_name
        profile.groom_name = groom_name
        profile.wedding_date = wedding_date
        profile.location = location
        profile.total_budget = total_budget

        db.commit()

        return True

    except Exception as e:
        db.rollback()
        print("Error updating wedding profile:", e)
        return False

    finally:
        db.close()