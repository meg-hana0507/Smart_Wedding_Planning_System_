
# ============================================================
# MODULE 5 - EVENT AND TASK HANDLER
# ============================================================

# Temporary sample data
# Later, connect this with the actual Module 5 database.

event_data = [
    {
        "id": 1,
        "event_name": "Mehendi Ceremony",
        "event_date": "2027-02-12",
        "event_time": "10:00 AM",
        "location": "Home",
        "status": "Scheduled"
    },
    {
        "id": 2,
        "event_name": "Sangeet Ceremony",
        "event_date": "2027-02-13",
        "event_time": "06:00 PM",
        "location": "Grand Palace Hall",
        "status": "Scheduled"
    },
    {
        "id": 3,
        "event_name": "Wedding Ceremony",
        "event_date": "2027-02-14",
        "event_time": "09:00 AM",
        "location": "Grand Palace Hall",
        "status": "Scheduled"
    },
    {
        "id": 4,
        "event_name": "Reception",
        "event_date": "2027-02-14",
        "event_time": "06:00 PM",
        "location": "Grand Palace Hall",
        "status": "Scheduled"
    }
]


task_data = [
    {
        "id": 1,
        "task_name": "Book wedding photographer",
        "status": "Completed",
        "priority": "High"
    },
    {
        "id": 2,
        "task_name": "Finalize decoration",
        "status": "Pending",
        "priority": "High"
    },
    {
        "id": 3,
        "task_name": "Send invitations",
        "status": "Completed",
        "priority": "Medium"
    },
    {
        "id": 4,
        "task_name": "Confirm catering menu",
        "status": "Pending",
        "priority": "High"
    },
    {
        "id": 5,
        "task_name": "Arrange guest transportation",
        "status": "Pending",
        "priority": "Medium"
    }
]


# ============================================================
# EVENT SUMMARY
# ============================================================

def get_event_summary():

    total_events = len(event_data)

    scheduled = sum(
        1 for event in event_data
        if event["status"] == "Scheduled"
    )

    return {
        "total_events": total_events,
        "scheduled_events": scheduled
    }


# ============================================================
# GET ALL EVENTS
# ============================================================

def get_all_events():

    details = []

    for event in event_data:

        details.append(
            f'Event: {event["event_name"]}\n'
            f'Date: {event["event_date"]}\n'
            f'Time: {event["event_time"]}\n'
            f'Location: {event["location"]}\n'
            f'Status: {event["status"]}'
        )

    return "Your wedding event schedule:\n\n" + "\n\n".join(details)


# ============================================================
# GET PENDING TASKS
# ============================================================

def get_pending_tasks():

    pending = [
        task for task in task_data
        if task["status"] == "Pending"
    ]

    if not pending:
        return "You have no pending tasks."

    details = "\n".join(
        f'- {task["task_name"]} ({task["priority"]} Priority)'
        for task in pending
    )

    return (
        f"Your pending tasks ({len(pending)}):\n\n{details}"
    )


# ============================================================
# GET COMPLETED TASKS
# ============================================================

def get_completed_tasks():

    completed = [
        task for task in task_data
        if task["status"] == "Completed"
    ]

    if not completed:
        return "No tasks have been completed yet."

    details = "\n".join(
        f'- {task["task_name"]}'
        for task in completed
    )

    return (
        f"Completed tasks ({len(completed)}):\n\n{details}"
    )


# ============================================================
# GET TASK SUMMARY
# ============================================================

def get_task_summary():

    total_tasks = len(task_data)

    completed = sum(
        1 for task in task_data
        if task["status"] == "Completed"
    )

    pending = sum(
        1 for task in task_data
        if task["status"] == "Pending"
    )

    return {
        "total_tasks": total_tasks,
        "completed_tasks": completed,
        "pending_tasks": pending
    }


# ============================================================
# HANDLE EVENT QUESTIONS
# ============================================================

def handle_event_question(message: str):

    message = message.lower().strip()

    summary = get_task_summary()

    # Pending tasks
    if "pending task" in message or "pending tasks" in message:

        return get_pending_tasks()

    # Completed tasks
    elif "completed task" in message or "completed tasks" in message:

        return get_completed_tasks()

    # Task summary
    elif "task" in message:

        return (
            "Wedding Task Summary:\n\n"
            f'Total Tasks: {summary["total_tasks"]}\n'
            f'Completed: {summary["completed_tasks"]}\n'
            f'Pending: {summary["pending_tasks"]}'
        )

    # Event count
    elif "how many" in message or "event count" in message:

        event_summary = get_event_summary()

        return (
            f'Total Events: {event_summary["total_events"]}\n'
            f'Scheduled Events: {event_summary["scheduled_events"]}'
        )

    # Full event schedule
    elif any(word in message for word in [
        "schedule",
        "event",
        "timeline",
        "ceremony"
    ]):

        return get_all_events()

    else:

        return (
            "I can help you with:\n\n"
            "1. Show all wedding events\n"
            "2. Show event schedule\n"
            "3. How many events are planned?\n"
            "4. Show pending tasks\n"
            "5. Show completed tasks\n"
            "6. Show task summary"
        )
