from database.initialize_db import SessionLocal
from database.models import WeddingProfile

# 1. Save or Update Wedding Profile (Backend)
def save_wedding_profile(user_id: int, bride: str, groom: str, wedding_date, location: str, budget: float):
    if not bride or not groom or not location:
        return False, "Bride name, Groom name, and Location are required"

    db = SessionLocal()
    profile = db.query(WeddingProfile).filter_by(user_id=user_id).first()

    if profile:
        profile.bride_name = bride
        profile.groom_name = groom
        profile.wedding_date = wedding_date
        profile.location = location
        profile.total_budget = budget
    else:
        profile = WeddingProfile(
            user_id=user_id,
            bride_name=bride,
            groom_name=groom,
            wedding_date=wedding_date,
            location=location,
            total_budget=budget
        )
        db.add(profile)

    db.commit()
    db.close()
    return True, "Wedding profile saved successfully"


# 2. Fetch Wedding Profile (Backend)
def get_wedding_profile(user_id: int):
    db = SessionLocal()
    profile = db.query(WeddingProfile).filter_by(user_id=user_id).first()
    db.close()
    return profile