from database.initialize_db import SessionLocal
from database.models import Event, Task, WeddingProfile

VALID_STATUSES = ("Pending", "In-Progress", "Completed")
VALID_PRIORITIES = ("High", "Medium", "Low")


def create_task(wedding_id: int, task_name: str, event_id=None, deadline=None, priority: str = "Medium"):
    """Add a preparation task (linked to an event or general wedding task)."""
    if not task_name or not task_name.strip():
        return False, "Task name is required"
    if priority not in VALID_PRIORITIES:
        return False, f"Priority must be one of {VALID_PRIORITIES}"

    db = SessionLocal()
    try:
        wedding = db.query(WeddingProfile).filter_by(id=wedding_id).first()
        if not wedding:
            return False, "Wedding profile not found"

        if event_id is not None:
            event = db.query(Event).filter_by(id=event_id, wedding_id=wedding_id).first()
            if not event:
                return False, "Linked event not found for this wedding"

        new_task = Task(
            wedding_id=wedding_id,
            event_id=event_id,
            task_name=task_name.strip(),
            deadline=deadline,
            status="Pending",
            priority=priority,
        )
        db.add(new_task)
        db.commit()
        db.refresh(new_task)
        return True, new_task.id
    except Exception as e:
        db.rollback()
        return False, f"Database error: {e}"
    finally:
        db.close()


def update_task(task_id: int, task_name: str = None, deadline=None, status: str = None, priority: str = None):
    """Update a task's title, deadline, status, or priority."""
    if status is not None and status not in VALID_STATUSES:
        return False, f"Status must be one of {VALID_STATUSES}"
    if priority is not None and priority not in VALID_PRIORITIES:
        return False, f"Priority must be one of {VALID_PRIORITIES}"

    db = SessionLocal()
    try:
        task = db.query(Task).filter_by(id=task_id).first()
        if not task:
            return False, "Task not found"

        if task_name is not None:
            if not task_name.strip():
                return False, "Task name cannot be empty"
            task.task_name = task_name.strip()
        if deadline is not None:
            task.deadline = deadline
        if status is not None:
            task.status = status
        if priority is not None:
            task.priority = priority

        db.commit()
        return True, "Task updated successfully"
    except Exception as e:
        db.rollback()
        return False, f"Database error: {e}"
    finally:
        db.close()


def update_task_status(task_id: int, status: str):
    """Convenience helper to update only a task's completion status."""
    return update_task(task_id, status=status)


def get_tasks(wedding_id: int, status: str = None, priority: str = None, event_id: int = None):
    """Fetch tasks for a wedding with optional status, priority, or event filters."""
    db = SessionLocal()
    try:
        query = db.query(Task).filter(Task.wedding_id == wedding_id)
        if status:
            query = query.filter(Task.status == status)
        if priority:
            query = query.filter(Task.priority == priority)
        if event_id is not None:
            query = query.filter(Task.event_id == event_id)
        return query.order_by(Task.deadline).all()
    finally:
        db.close()


def delete_task(task_id: int):
    """Delete a preparation task by ID."""
    db = SessionLocal()
    try:
        task = db.query(Task).filter_by(id=task_id).first()
        if not task:
            return False, "Task not found"
        db.delete(task)
        db.commit()
        return True, "Task deleted successfully"
    except Exception as e:
        db.rollback()
        return False, f"Database error: {e}"
    finally:
        db.close()


def get_planning_progress(wedding_id: int):
    """Calculate task status counts and overall planning completion percentage."""
    db = SessionLocal()
    try:
        tasks = db.query(Task).filter(Task.wedding_id == wedding_id).all()
        total = len(tasks)
        completed = sum(1 for t in tasks if t.status == "Completed")
        in_progress = sum(1 for t in tasks if t.status == "In-Progress")
        pending = sum(1 for t in tasks if t.status == "Pending")
        percentage = round((completed / total) * 100, 1) if total > 0 else 0.0

        return {
            "total_tasks": total,
            "completed": completed,
            "in_progress": in_progress,
            "pending": pending,
            "completion_percentage": percentage,
        }
    finally:
        db.close()
