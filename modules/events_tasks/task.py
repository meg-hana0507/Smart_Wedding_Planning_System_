
import streamlit as st
import pandas as pd

from database.database import SessionLocal
from database.models import Task, Event, WeddingProfile


def _check_wedding(db, user_id, wedding_id):
    return db.query(WeddingProfile).filter_by(
        id=wedding_id,
        user_id=user_id
    ).first()


def add_task(user_id, wedding_id, task_name, event_id=None):

    if not task_name or not task_name.strip():
        return False, "Task name is required."

    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found or access denied."

        if event_id is not None:
            event = db.query(Event).filter_by(
                id=event_id,
                wedding_id=wedding_id
            ).first()

            if not event:
                return False, "Selected event not found."

        task = Task(
            wedding_id=wedding_id,
            event_id=event_id,
            task_name=task_name.strip()
        )

        db.add(task)
        db.commit()

        return True, "Task created successfully."

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def get_tasks(user_id, wedding_id):

    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found or access denied."

        tasks = db.query(Task).filter_by(
            wedding_id=wedding_id
        ).order_by(Task.id.desc()).all()

        result = []

        for task in tasks:

            event = None

            if task.event_id:
                event = db.query(Event).filter_by(
                    id=task.event_id,
                    wedding_id=wedding_id
                ).first()

            result.append({
                "id": task.id,
                "task_name": task.task_name,
                "event_id": task.event_id,
                "event_name": event.event_name if event else "General Task"
            })

        return True, result

    except Exception as e:
        return False, str(e)

    finally:
        db.close()


def update_task(
    user_id,
    wedding_id,
    task_id,
    task_name,
    event_id=None
):

    if not task_name or not task_name.strip():
        return False, "Task name is required."

    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found or access denied."

        task = db.query(Task).filter_by(
            id=task_id,
            wedding_id=wedding_id
        ).first()

        if not task:
            return False, "Task not found."

        if event_id is not None:
            event = db.query(Event).filter_by(
                id=event_id,
                wedding_id=wedding_id
            ).first()

            if not event:
                return False, "Selected event not found."

        task.task_name = task_name.strip()
        task.event_id = event_id

        db.commit()

        return True, "Task updated successfully."

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def delete_task(user_id, wedding_id, task_id):

    db = SessionLocal()

    try:
        if not _check_wedding(db, user_id, wedding_id):
            return False, "Wedding not found or access denied."

        task = db.query(Task).filter_by(
            id=task_id,
            wedding_id=wedding_id
        ).first()

        if not task:
            return False, "Task not found."

        db.delete(task)
        db.commit()

        return True, "Task deleted successfully."

    except Exception as e:
        db.rollback()
        return False, str(e)

    finally:
        db.close()


def render_task_management(user_id, wedding_id):

    st.subheader("✅ Task Management")

    success, tasks = get_tasks(user_id, wedding_id)

    if not success:
        st.error(tasks)
        return

    from modules.events_tasks.event import get_events

    success, events = get_events(user_id, wedding_id)

    if not success:
        st.error(events)
        return

    event_options = {"General Task": None}

    for event in events:
        event_options[
            f'{event["event_name"]} (ID: {event["id"]})'
        ] = event["id"]

    total_tasks = len(tasks)

    st.metric("Total Tasks", total_tasks)

    with st.expander("➕ Create New Task"):

        with st.form("create_task_form", clear_on_submit=True):

            task_name = st.text_input("Task Name")

            selected_event = st.selectbox(
                "Assign to Event",
                list(event_options.keys())
            )

            submit = st.form_submit_button(
                "Create Task",
                type="primary"
            )

        if submit:

            success, message = add_task(
                user_id,
                wedding_id,
                task_name,
                event_options[selected_event]
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.divider()

    st.subheader("Task List")

    if not tasks:
        st.info("No tasks created yet.")
        return

    st.dataframe(
        pd.DataFrame(tasks),
        use_container_width=True,
        hide_index=True
    )

    task_options = {
        f'{task["task_name"]} (ID: {task["id"]})': task
        for task in tasks
    }

    selected = st.selectbox(
        "Select Task",
        list(task_options.keys())
    )

    task = task_options[selected]

    current_event = "General Task"

    for label, event_id in event_options.items():
        if event_id == task["event_id"]:
            current_event = label
            break

    with st.form(f'edit_task_{task["id"]}'):

        task_name = st.text_input(
            "Task Name",
            task["task_name"]
        )

        selected_event = st.selectbox(
            "Assign to Event",
            list(event_options.keys()),
            index=list(event_options.keys()).index(current_event)
        )

        update = st.form_submit_button("Update Task")

    if update:

        success, message = update_task(
            user_id,
            wedding_id,
            task["id"],
            task_name,
            event_options[selected_event]
        )

        if success:
            st.success(message)
            st.rerun()
        else:
            st.error(message)

    if st.button(
        "🗑️ Delete Selected Task",
        key=f'delete_task_{task["id"]}'
    ):

        success, message = delete_task(
            user_id,
            wedding_id,
            task["id"]
        )

        if success:
            st.success(message)
            st.rerun()
        else:
            st.error(message)
