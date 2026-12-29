
from datetime import date, time

from database.connection import SessionLocal
from database.models import Event


# ============================================================
# VALIDATION
# ============================================================

def _validate_event(event_name, start_time=None, end_time=None):
    if not event_name or not event_name.strip():
        raise ValueError("Event name is required.")

    if start_time and end_time and end_time <= start_time:
        raise ValueError("End time must be later than start time.")


def _check_duplicate_event(
    db,
    wedding_id,
    event_name,
    event_date,
    exclude_event_id=None,
):
    existing_events = (
        db.query(Event)
        .filter(Event.wedding_id == wedding_id)
        .all()
    )

    normalized_name = " ".join(event_name.strip().lower().split())

    for event in existing_events:
        if exclude_event_id and event.id == exclude_event_id:
            continue

        existing_name = " ".join(
            event.event_name.strip().lower().split()
        )

        if (
            existing_name == normalized_name
            and event.event_date == event_date
        ):
            raise ValueError(
                "An event with the same name and date already exists."
            )


# ============================================================
# GET ALL EVENTS
# ============================================================

def get_events(wedding_id):
    db = SessionLocal()

    try:
        return (
            db.query(Event)
            .filter(Event.wedding_id == wedding_id)
            .order_by(Event.event_date, Event.start_time)
            .all()
        )
    finally:
        db.close()


# ============================================================
# GET EVENT BY ID
# ============================================================

def get_event_by_id(event_id, wedding_id):
    db = SessionLocal()

    try:
        return (
            db.query(Event)
            .filter(
                Event.id == event_id,
                Event.wedding_id == wedding_id,
            )
            .first()
        )
    finally:
        db.close()


# ============================================================
# ADD EVENT
# ============================================================

def add_event(
    wedding_id,
    event_name,
    event_date=None,
    start_time=None,
    end_time=None,
    location=None,
):
    _validate_event(event_name, start_time, end_time)

    db = SessionLocal()

    try:
        _check_duplicate_event(
            db,
            wedding_id,
            event_name,
            event_date,
        )

        event = Event(
            wedding_id=wedding_id,
            event_name=event_name.strip(),
            event_date=event_date,
            start_time=start_time,
            end_time=end_time,
            location=location.strip() if location else None,
        )

        db.add(event)
        db.commit()

        return event.id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ============================================================
# UPDATE EVENT
# ============================================================

def update_event(
    event_id,
    wedding_id,
    event_name,
    event_date=None,
    start_time=None,
    end_time=None,
    location=None,
):
    _validate_event(event_name, start_time, end_time)

    db = SessionLocal()

    try:
        event = (
            db.query(Event)
            .filter(
                Event.id == event_id,
                Event.wedding_id == wedding_id,
            )
            .first()
        )

        if event is None:
            return False

        _check_duplicate_event(
            db,
            wedding_id,
            event_name,
            event_date,
            exclude_event_id=event_id,
        )

        event.event_name = event_name.strip()
        event.event_date = event_date
        event.start_time = start_time
        event.end_time = end_time
        event.location = location.strip() if location else None

        db.commit()
        return True

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ============================================================
# DELETE EVENT
# ============================================================

def delete_event(event_id, wedding_id):
    db = SessionLocal()

    try:
        event = (
            db.query(Event)
            .filter(
                Event.id == event_id,
                Event.wedding_id == wedding_id,
            )
            .first()
        )

        if event is None:
            return False

        db.delete(event)
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
