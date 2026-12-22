
import streamlit as st
import pandas as pd

from datetime import date, time
from database.database import SessionLocal
from database.models import Event, WeddingProfile


def _check_wedding(db, user_id, wedding_id):
    return db.query(WeddingProfile).filter_by(
        id=wedding_id,
        user_id=user_id
    ).first()


def add_event(
    user_id,
    wedding_id,
    event_name,
    event_date,
    start_time,
    end_time,
    location
):
    if not event_name or not event_name.strip():
        return False, "Event name is required."

    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found or access denied."

        event = Event(
            wedding_id=wedding_id,
            event_name=event_name.strip(),
            event_date=event_date,
            start_time=start_time,
            end_time=end_time,
            location=location.strip() if location else None
        )

        db.add(event)
        db.commit()

        return True, "Event created successfully."

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def get_events(user_id, wedding_id):
    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found or access denied."

        events = db.query(Event).filter_by(
            wedding_id=wedding_id
        ).order_by(Event.event_date).all()

        result = []

        for event in events:
            result.append({
                "id": event.id,
                "event_name": event.event_name,
                "event_date": event.event_date,
                "start_time": event.start_time,
                "end_time": event.end_time,
                "location": event.location
            })

        return True, result

    except Exception as e:
        return False, str(e)

    finally:
        db.close()


def update_event(
    user_id,
    wedding_id,
    event_id,
    event_name,
    event_date,
    start_time,
    end_time,
    location
):
    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found or access denied."

        event = db.query(Event).filter_by(
            id=event_id,
            wedding_id=wedding_id
        ).first()

        if not event:
            return False, "Event not found."

        event.event_name = event_name.strip()
        event.event_date = event_date
        event.start_time = start_time
        event.end_time = end_time
        event.location = location.strip() if location else None

        db.commit()

        return True, "Event updated successfully."

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def delete_event(user_id, wedding_id, event_id):
    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found or access denied."

        event = db.query(Event).filter_by(
            id=event_id,
            wedding_id=wedding_id
        ).first()

        if not event:
            return False, "Event not found."

        db.delete(event)
        db.commit()

        return True, "Event deleted successfully."

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def render_event_management(user_id, wedding_id):
    st.subheader("📅 Event Management")

    success, events = get_events(user_id, wedding_id)

    if not success:
        st.error(events)
        return

    col1, col2 = st.columns(2)
    col1.metric("Total Events", len(events))
    col2.metric(
        "Upcoming Events",
        sum(
            str(e["event_date"]) >= str(date.today())
            for e in events
        )
    )

    with st.expander("➕ Create New Event"):

        with st.form("create_event_form", clear_on_submit=True):

            name = st.text_input("Event Name")

            event_date = st.date_input(
                "Event Date",
                value=date.today()
            )

            c1, c2 = st.columns(2)

            start = c1.time_input(
                "Start Time",
                value=time(9, 0)
            )

            end = c2.time_input(
                "End Time",
                value=time(12, 0)
            )

            location = st.text_input("Event Location")

            submit = st.form_submit_button(
                "Create Event",
                type="primary"
            )

        if submit:

            if end <= start:
                st.error("End time must be later than start time.")
            else:
                success, message = add_event(
                    user_id,
                    wedding_id,
                    name,
                    event_date,
                    start,
                    end,
                    location
                )

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

    st.divider()
    st.subheader("Wedding Event Schedule")

    if not events:
        st.info("No events created yet.")
        return

    st.dataframe(
        pd.DataFrame(events),
        use_container_width=True,
        hide_index=True
    )

    options = {
        f'{e["event_name"]} (ID: {e["id"]})': e
        for e in events
    }

    selected = st.selectbox(
        "Select Event to Edit or Delete",
        list(options.keys())
    )

    event = options[selected]

    with st.form(f'edit_event_{event["id"]}'):

        name = st.text_input(
            "Event Name",
            event["event_name"]
        )

        event_date = st.date_input(
            "Event Date",
            value=event["event_date"]
        )

        start = st.time_input(
            "Start Time",
            value=event["start_time"] or time(9, 0)
        )

        end = st.time_input(
            "End Time",
            value=event["end_time"] or time(12, 0)
        )

        location = st.text_input(
            "Location",
            event["location"] or ""
        )

        update = st.form_submit_button("Update Event")

    if update:

        if end <= start:
            st.error("End time must be later than start time.")
        else:
            success, message = update_event(
                user_id,
                wedding_id,
                event["id"],
                name,
                event_date,
                start,
                end,
                location
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    if st.button(
        "Delete Selected Event",
        key=f'delete_event_{event["id"]}'
    ):
        success, message = delete_event(
            user_id,
            wedding_id,
            event["id"]
        )

        if success:
            st.success(message)
            st.rerun()
        else:
            st.error(message)
