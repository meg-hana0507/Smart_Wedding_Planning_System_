from datetime import date
from database.initialize_db import SessionLocal
from database.models import Event, WeddingProfile


def create_event(wedding_id: int, event_name: str, event_date, start_time=None, end_time=None, location: str = ""):
    """Create a new wedding function in the events table."""
    if not event_name or not event_name.strip() or not event_date:
        return False, "Event name and event date are required"
    if start_time and end_time and end_time <= start_time:
        return False, "End time must be after start time"

    db = SessionLocal()
    try:
        wedding = db.query(WeddingProfile).filter_by(id=wedding_id).first()
        if not wedding:
            return False, "Wedding profile not found"

        new_event = Event(
            wedding_id=wedding_id,
            event_name=event_name.strip(),
            event_date=event_date,
            start_time=start_time,
            end_time=end_time,
            location=location.strip() if location else None,
        )
        db.add(new_event)
        db.commit()
        db.refresh(new_event)
        return True, new_event.id
    except Exception as e:
        db.rollback()
        return False, f"Database error: {e}"
    finally:
        db.close()


def update_event(event_id: int, event_name: str, event_date, start_time=None, end_time=None, location: str = ""):
    """Update an existing wedding function's details."""
    if not event_name or not event_name.strip() or not event_date:
        return False, "Event name and event date are required"
    if start_time and end_time and end_time <= start_time:
        return False, "End time must be after start time"

    db = SessionLocal()
    try:
        event = db.query(Event).filter_by(id=event_id).first()
        if not event:
            return False, "Event not found"

        event.event_name = event_name.strip()
        event.event_date = event_date
        event.start_time = start_time
        event.end_time = end_time
        event.location = location.strip() if location else None
        db.commit()
        return True, "Event updated successfully"
    except Exception as e:
        db.rollback()
        return False, f"Database error: {e}"
    finally:
        db.close()


def get_events(wedding_id: int, upcoming_only: bool = False):
    """Fetch all events (or only upcoming events) for a wedding profile."""
    db = SessionLocal()
    try:
        query = db.query(Event).filter(Event.wedding_id == wedding_id)
        if upcoming_only:
            query = query.filter(Event.event_date >= date.today())
        return query.order_by(Event.event_date, Event.start_time).all()
    finally:
        db.close()


def delete_event(event_id: int):
    """Delete a wedding function by ID."""
    db = SessionLocal()
    try:
        event = db.query(Event).filter_by(id=event_id).first()
        if not event:
            return False, "Event not found"
        db.delete(event)
        db.commit()
        return True, "Event deleted successfully"
    except Exception as e:
        db.rollback()
        return False, f"Database error: {e}"
    finally:
        db.close()
