from datetime import date
import streamlit as st
import pandas as pd

from database.database import SessionLocal
from database.models import Task, Event, WeddingProfile
from modules.events.task_tracker import (
    VALID_PRIORITIES,
    VALID_STATUSES,
    get_planning_progress,
)


def _check_wedding(db, user_id, wedding_id):
    return db.query(WeddingProfile).filter_by(
        id=wedding_id,
        user_id=user_id
    ).first()


def add_task(
    user_id,
    wedding_id,
    task_name,
    event_id=None,
    deadline=None,
    priority="Medium"
):
    if not task_name or not task_name.strip():
        return False, "Task name is required."
    if priority not in VALID_PRIORITIES:
        return False, f"Priority must be one of {VALID_PRIORITIES}."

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
            task_name=task_name.strip(),
            deadline=deadline,
            status="Pending",
            priority=priority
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
                "event_name": event.event_name if event else "General Task",
                "deadline": task.deadline,
                "status": task.status or "Pending",
                "priority": task.priority or "Medium",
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
    event_id=None,
    deadline=None,
    status="Pending",
    priority="Medium"
):
    if not task_name or not task_name.strip():
        return False, "Task name is required."
    if status not in VALID_STATUSES:
        return False, f"Status must be one of {VALID_STATUSES}."
    if priority not in VALID_PRIORITIES:
        return False, f"Priority must be one of {VALID_PRIORITIES}."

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
        task.deadline = deadline
        task.status = status
        task.priority = priority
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
    st.subheader("✅ Task Management & Planning Progress")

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
        event_options[f'{event["event_name"]} (ID: {event["id"]})'] = event["id"]

    progress = get_planning_progress(wedding_id)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Tasks", progress["total_tasks"])
    m2.metric("Pending", progress["pending"])
    m3.metric("In-Progress", progress["in_progress"])
    m4.metric("Completed", progress["completed"])

    st.caption(f"Overall planning progress: **{progress['completion_percentage']}%**")
    st.progress(progress["completion_percentage"] / 100.0)

    with st.expander("➕ Create New Task"):
        with st.form("create_task_form", clear_on_submit=True):
            task_name = st.text_input("Task Name")
            c1, c2, c3 = st.columns(3)
            with c1:
                selected_event = st.selectbox("Assign to Event", list(event_options.keys()))
            with c2:
                deadline = st.date_input("Deadline", value=date.today())
            with c3:
                priority = st.selectbox("Priority", list(VALID_PRIORITIES), index=1)

            submit = st.form_submit_button("Create Task", type="primary")

        if submit:
            ok, message = add_task(
                user_id,
                wedding_id,
                task_name,
                event_options[selected_event],
                deadline=deadline,
                priority=priority,
            )
            if ok:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.divider()
    st.subheader("Task List")

    if not tasks:
        st.info("No tasks created yet.")
        return

    st.dataframe(pd.DataFrame(tasks), use_container_width=True, hide_index=True)

    task_options = {f'{task["task_name"]} (ID: {task["id"]})': task for task in tasks}
    selected = st.selectbox("Select Task to Edit or Delete", list(task_options.keys()))
    task = task_options[selected]

    current_event = "General Task"
    for label, eid in event_options.items():
        if eid == task["event_id"]:
            current_event = label
            break

    with st.form(f'edit_task_{task["id"]}'):
        task_name = st.text_input("Task Name", task["task_name"])
        c1, c2 = st.columns(2)
        with c1:
            selected_event = st.selectbox(
                "Assign to Event",
                list(event_options.keys()),
                index=list(event_options.keys()).index(current_event),
            )
            status = st.selectbox(
                "Status",
                list(VALID_STATUSES),
                index=list(VALID_STATUSES).index(task["status"]) if task["status"] in VALID_STATUSES else 0,
            )
        with c2:
            deadline = st.date_input("Deadline", value=task["deadline"] or date.today())
            priority = st.selectbox(
                "Priority",
                list(VALID_PRIORITIES),
                index=list(VALID_PRIORITIES).index(task["priority"]) if task["priority"] in VALID_PRIORITIES else 1,
            )

        update = st.form_submit_button("Update Task")

    if update:
        ok, message = update_task(
            user_id,
            wedding_id,
            task["id"],
            task_name,
            event_options[selected_event],
            deadline=deadline,
            status=status,
            priority=priority,
        )
        if ok:
            st.success(message)
            st.rerun()
        else:
            st.error(message)

    if st.button("🗑️ Delete Selected Task", key=f'delete_task_{task["id"]}'):
        ok, message = delete_task(user_id, wedding_id, task["id"])
        if ok:
            st.success(message)
            st.rerun()
        else:
            st.error(message)
