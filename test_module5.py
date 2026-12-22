from datetime import date, time
from modules.events import (
    create_event,
    update_event,
    get_events,
    delete_event,
    create_task,
    update_task_status,
    get_tasks,
    delete_task,
    get_planning_progress,
)

print("=" * 55)
print("TESTING MODULE 5 BACKEND (EVENTS & TASKS)")
print("=" * 55)

wedding_id = 1

# 1. Test Event Creation & Update
print("\n1. Testing Event Creation & Update:")
ok, event_id = create_event(
    wedding_id=wedding_id,
    event_name="Sangeet Night",
    event_date=date(2026, 12, 24),
    start_time=time(18, 0),
    end_time=time(22, 0),
    location="Grand Lawn",
)
print(f"   Create Event: {ok} (ID: {event_id})")

ok, msg = update_event(
    event_id=event_id,
    event_name="Sangeet & DJ Night",
    event_date=date(2026, 12, 24),
    start_time=time(18, 30),
    end_time=time(22, 30),
    location="Royal Courtyard",
)
print(f"   Update Event: {ok} - {msg}")

upcoming = get_events(wedding_id, upcoming_only=True)
print(f"   Upcoming Events Found: {len(upcoming)}")

# 2. Test Task Creation, Status Updates & Filtering
print("\n2. Testing Task Creation & Status Tracking:")
ok, event_task_id = create_task(
    wedding_id=wedding_id,
    task_name="Finalize Stage Lighting",
    event_id=event_id,
    deadline=date(2026, 12, 15),
    priority="High",
)
print(f"   Create Event Task: {ok} (ID: {event_task_id})")

ok, general_task_id = create_task(
    wedding_id=wedding_id,
    task_name="Arrange Guest Airport Pickup",
    event_id=None,
    deadline=date(2026, 12, 20),
    priority="Medium",
)
print(f"   Create General Task: {ok} (ID: {general_task_id})")

print("   Mark In-Progress:", update_task_status(general_task_id, "In-Progress"))
print("   Mark Completed  :", update_task_status(event_task_id, "Completed"))

high_tasks = get_tasks(wedding_id, priority="High")
print(f"   High Priority Tasks: {len(high_tasks)}")

# 3. Test Overall Planning Progress
print("\n3. Testing Overall Planning Progress:")
progress = get_planning_progress(wedding_id)
print(f"   Progress Summary: {progress}")

# 4. Clean up temporary test records
print("\n4. Cleaning up temporary test records:")
print("   Delete Event Task  :", delete_task(event_task_id))
print("   Delete General Task:", delete_task(general_task_id))
print("   Delete Test Event  :", delete_event(event_id))

print("\n" + "=" * 55)
print("ALL MODULE 5 BACKEND CHECKS COMPLETED!")
print("=" * 55)
