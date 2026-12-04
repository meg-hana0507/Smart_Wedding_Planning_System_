from database.initialize_db import SessionLocal
from database.models import WeddingProfile

 
# Convert wedding profile into a safe dictionary
def _profile_to_dict(profile):
    if not profile:
        return None

    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "bride_name": profile.bride_name,
        "groom_name": profile.groom_name,
        "wedding_date": profile.wedding_date,
        "location": profile.location,
        "total_budget": profile.total_budget
    }


# 1. Create wedding profile
def create_wedding(user_id, bride_name, groom_name,
                   wedding_date, location, total_budget):

    if not bride_name or not bride_name.strip():
        return False, "Bride name is required"

    if not groom_name or not groom_name.strip():
        return False, "Groom name is required"

    if not location or not location.strip():
        return False, "Wedding location is required"

    if total_budget is not None and total_budget < 0:
        return False, "Budget cannot be negative"

    db = SessionLocal()

    try:
        existing = db.query(WeddingProfile).filter_by(
            user_id=user_id
        ).first()

        if existing:
            return False, "A wedding profile already exists for this user"

        profile = WeddingProfile(
            user_id=user_id,
            bride_name=bride_name.strip(),
            groom_name=groom_name.strip(),
            wedding_date=wedding_date,
            location=location.strip(),
            total_budget=total_budget
        )

        db.add(profile)
        db.commit()
        db.refresh(profile)

        return True, {
            "message": "Wedding profile created successfully",
            "wedding": _profile_to_dict(profile)
        }

    except Exception as e:
        db.rollback()
        return False, f"Unable to create wedding: {str(e)}"

    finally:
        db.close()


# 2. View wedding profile
def get_wedding(user_id):

    db = SessionLocal()

    try:
        profile = db.query(WeddingProfile).filter_by(
            user_id=user_id
        ).first()

        if not profile:
            return False, "No wedding profile found"

        return True, _profile_to_dict(profile)

    finally:
        db.close()


# 3. Update wedding profile
def update_wedding(user_id, bride_name=None, groom_name=None,
                   wedding_date=None, location=None,
                   total_budget=None):

    db = SessionLocal()

    try:
        profile = db.query(WeddingProfile).filter_by(
            user_id=user_id
        ).first()

        if not profile:
            return False, "Wedding profile not found"

        if bride_name is not None:
            if not bride_name.strip():
                return False, "Bride name cannot be empty"
            profile.bride_name = bride_name.strip()

        if groom_name is not None:
            if not groom_name.strip():
                return False, "Groom name cannot be empty"
            profile.groom_name = groom_name.strip()

        if wedding_date is not None:
            profile.wedding_date = wedding_date

        if location is not None:
            if not location.strip():
                return False, "Location cannot be empty"
            profile.location = location.strip()

        if total_budget is not None:
            if total_budget < 0:
                return False, "Budget cannot be negative"
            profile.total_budget = total_budget

        db.commit()
        db.refresh(profile)

        return True, {
            "message": "Wedding profile updated successfully",
            "wedding": _profile_to_dict(profile)
        }

    except Exception as e:
        db.rollback()
        return False, f"Unable to update wedding: {str(e)}"

    finally:
        db.close()


# 4. Delete wedding profile
def delete_wedding(user_id):

    db = SessionLocal()

    try:
        profile = db.query(WeddingProfile).filter_by(
            user_id=user_id
        ).first()

        if not profile:
            return False, "Wedding profile not found"

        db.delete(profile)
        db.commit()

        return True, "Wedding profile deleted successfully"

    except Exception as e:
        db.rollback()
        return False, f"Unable to delete wedding: {str(e)}"

    finally:
        db.close()
