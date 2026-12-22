
from database.connection import SessionLocal
from database.models import Task, Event


TASK_STATUSES = ["Pending", "In Progress", "Completed"]
TASK_PRIORITIES = ["High", "Medium", "Low"]


# ============================================================
# VALIDATION
# ============================================================

def _validate_task(task_name, status, priority):
    if not task_name or not task_name.strip():
        raise ValueError("Task name is required.")

    if status not in TASK_STATUSES:
        raise ValueError("Invalid task status.")

    if priority not in TASK_PRIORITIES:
        raise ValueError("Invalid task priority.")


def _validate_event(db, wedding_id, event_id):
    if event_id is None:
        return

    event = (
        db.query(Event)
        .filter(
            Event.id == event_id,
            Event.wedding_id == wedding_id,
        )
        .first()
    )

    if event is None:
        raise ValueError("Please select a valid wedding event.")


def _check_duplicate_task(
    db,
    wedding_id,
    task_name,
    deadline,
    event_id,
    exclude_task_id=None,
):
    tasks = (
        db.query(Task)
        .filter(Task.wedding_id == wedding_id)
        .all()
    )

    normalized_name = " ".join(task_name.strip().lower().split())

    for task in tasks:
        if exclude_task_id and task.id == exclude_task_id:
            continue

        existing_name = " ".join(
            task.task_name.strip().lower().split()
        )

        if (
            existing_name == normalized_name
            and task.deadline == deadline
            and task.event_id == event_id
        ):
            raise ValueError(
                "This task already exists for the selected event and deadline."
            )


# ============================================================
# GET ALL TASKS
# ============================================================

def get_tasks(wedding_id):
    db = SessionLocal()

    try:
        return (
            db.query(Task)
            .filter(Task.wedding_id == wedding_id)
            .order_by(Task.deadline, Task.id)
            .all()
        )
    finally:
        db.close()


# ============================================================
# GET TASK BY ID
# ============================================================

def get_task_by_id(task_id, wedding_id):
    db = SessionLocal()

    try:
        return (
            db.query(Task)
            .filter(
                Task.id == task_id,
                Task.wedding_id == wedding_id,
            )
            .first()
        )
    finally:
        db.close()


# ============================================================
# ADD TASK
# ============================================================

def add_task(
    wedding_id,
    task_name,
    deadline=None,
    status="Pending",
    priority="Medium",
    event_id=None,
):
    _validate_task(task_name, status, priority)

    db = SessionLocal()

    try:
        _validate_event(db, wedding_id, event_id)

        _check_duplicate_task(
            db,
            wedding_id,
            task_name,
            deadline,
            event_id,
        )

        task = Task(
            wedding_id=wedding_id,
            event_id=event_id,
            task_name=task_name.strip(),
            deadline=deadline,
            status=status,
            priority=priority,
        )

        db.add(task)
        db.commit()

        return task.id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ============================================================
# UPDATE TASK
# ============================================================

def update_task(
    task_id,
    wedding_id,
    task_name,
    deadline=None,
    status="Pending",
    priority="Medium",
    event_id=None,
):
    _validate_task(task_name, status, priority)

    db = SessionLocal()

    try:
        task = (
            db.query(Task)
            .filter(
                Task.id == task_id,
                Task.wedding_id == wedding_id,
            )
            .first()
        )

        if task is None:
            return False

        _validate_event(db, wedding_id, event_id)

        _check_duplicate_task(
            db,
            wedding_id,
            task_name,
            deadline,
            event_id,
            exclude_task_id=task_id,
        )

        task.task_name = task_name.strip()
        task.deadline = deadline
        task.status = status
        task.priority = priority
        task.event_id = event_id

        db.commit()
        return True

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ============================================================
# DELETE TASK
# ============================================================

def delete_task(task_id, wedding_id):
    db = SessionLocal()

    try:
        task = (
            db.query(Task)
            .filter(
                Task.id == task_id,
                Task.wedding_id == wedding_id,
            )
            .first()
        )

        if task is None:
            return False

        db.delete(task)
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
