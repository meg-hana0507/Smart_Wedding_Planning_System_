
from database.connection import SessionLocal
from database.models import (
    User,
    WeddingProfile,
    BudgetCategory,
    Expense,
    Guest,
    Invitation,
    Event,
    Task,
    Venue,
    VenueBooking,
    Vendor,
    VendorBooking,
)

from sqlalchemy import func


def _money(value):
    return f"Rs. {float(value or 0):,.2f}"


def _date(value):
    return value.strftime("%d %b %Y") if value else "Not specified"


def _time(value):
    return value.strftime("%I:%M %p") if value else "Not specified"


def get_admin_database_context(db):
    """
    Admin receives platform-wide aggregate information.
    Guest contact information and individual private records
    are deliberately excluded.
    """

    wedding_count = db.query(WeddingProfile).count()

    couple_count = db.query(User).filter(
        User.role == "couple"
    ).count()

    guest_count = db.query(Guest).count()

    event_count = db.query(Event).count()

    task_count = db.query(Task).count()

    pending_tasks = db.query(Task).filter(
        func.lower(Task.status) == "pending"
    ).count()

    pending_venue_bookings = db.query(VenueBooking).filter(
        func.lower(VenueBooking.booking_status) == "pending"
    ).count()

    pending_vendor_bookings = db.query(VendorBooking).filter(
        func.lower(VendorBooking.booking_status) == "pending"
    ).count()

    total_budget = db.query(
        func.coalesce(func.sum(WeddingProfile.total_budget), 0)
    ).scalar()

    total_expenses = db.query(
        func.coalesce(func.sum(Expense.amount), 0)
    ).scalar()

    total_vendors = db.query(Vendor).count()

    return f"""
VOWSPHERE ADMIN DATABASE REPORT

Total registered couples: {couple_count}
Total wedding profiles: {wedding_count}
Total registered guests: {guest_count}
Total planned events: {event_count}
Total tasks: {task_count}
Pending tasks: {pending_tasks}

Total venues: {db.query(Venue).count()}
Total vendors: {total_vendors}

Pending venue bookings: {pending_venue_bookings}
Pending vendor bookings: {pending_vendor_bookings}

Combined wedding budgets: {_money(total_budget)}
Combined recorded expenses: {_money(total_expenses)}
"""


def get_couple_database_context(db, user_id):
    """
    Fetch records belonging only to the authenticated couple.
    Never accept a wedding_id supplied by the chatbot or AI.
    """

    wedding = db.query(WeddingProfile).filter(
        WeddingProfile.user_id == user_id
    ).first()

    if not wedding:
        return """
No wedding profile is currently linked to this account.

Tell the couple to complete their Wedding Profile.
Do not invent budget, guest, event or booking information.
"""

    wedding_id = wedding.id

    # --------------------------------------------------
    # WEDDING PROFILE
    # --------------------------------------------------

    profile_info = f"""
WEDDING PROFILE

Bride: {wedding.bride_name}
Groom: {wedding.groom_name}
Wedding date: {_date(wedding.wedding_date)}
Location: {wedding.location or "Not specified"}
Total wedding budget: {_money(wedding.total_budget)}
"""

    # --------------------------------------------------
    # BUDGET AND EXPENSES
    # --------------------------------------------------

    categories = db.query(BudgetCategory).filter(
        BudgetCategory.wedding_id == wedding_id
    ).order_by(BudgetCategory.category_name).all()

    total_allocated = sum(
        float(category.allocated_amount or 0)
        for category in categories
    )

    total_spent = db.query(
        func.coalesce(func.sum(Expense.amount), 0)
    ).join(
        BudgetCategory,
        Expense.category_id == BudgetCategory.id
    ).filter(
        BudgetCategory.wedding_id == wedding_id
    ).scalar()

    budget_info = f"""
BUDGET SUMMARY

Total wedding budget: {_money(wedding.total_budget)}
Total category allocation: {_money(total_allocated)}
Total expenses recorded: {_money(total_spent)}
Remaining against total wedding budget:
{_money(float(wedding.total_budget or 0) - float(total_spent or 0))}
"""

    for category in categories:

        category_spent = db.query(
            func.coalesce(func.sum(Expense.amount), 0)
        ).filter(
            Expense.category_id == category.id
        ).scalar()

        allocated = float(category.allocated_amount or 0)
        spent = float(category_spent or 0)

        budget_info += f"""
Category: {category.category_name}
Allocated: {_money(allocated)}
Spent: {_money(spent)}
Remaining: {_money(allocated - spent)}
"""

    # --------------------------------------------------
    # GUESTS AND RSVP
    # --------------------------------------------------

    guest_count = db.query(Guest).filter(
        Guest.wedding_id == wedding_id
    ).count()

    invitation_records = db.query(
        Invitation
    ).join(
        Guest,
        Invitation.guest_id == Guest.id
    ).filter(
        Guest.wedding_id == wedding_id
    ).all()

    rsvp_confirmed = sum(
        1 for invitation in invitation_records
        if (invitation.rsvp_status or "").lower()
        in ("confirmed", "accepted", "yes")
    )

    rsvp_pending = sum(
        1 for invitation in invitation_records
        if (invitation.rsvp_status or "").lower() == "pending"
    )

    rsvp_declined = sum(
        1 for invitation in invitation_records
        if (invitation.rsvp_status or "").lower()
        in ("declined", "rejected", "no")
    )

    guest_info = f"""
GUEST SUMMARY

Total registered guests: {guest_count}
Confirmed RSVPs: {rsvp_confirmed}
Pending RSVPs: {rsvp_pending}
Declined RSVPs: {rsvp_declined}
"""

    # --------------------------------------------------
    # EVENTS
    # --------------------------------------------------

    events = db.query(Event).filter(
        Event.wedding_id == wedding_id
    ).order_by(Event.event_date).limit(30).all()

    event_info = "\nEVENT DETAILS\n"

    if not events:
        event_info += "No events have been created yet.\n"

    for event in events:
        event_info += f"""
Event: {event.event_name}
Date: {_date(event.event_date)}
Start: {_time(event.start_time)}
End: {_time(event.end_time)}
Location: {event.location or "Not specified"}
"""

    # --------------------------------------------------
    # TASKS
    # --------------------------------------------------

    tasks = db.query(Task).filter(
        Task.wedding_id == wedding_id
    ).order_by(Task.deadline).limit(40).all()

    task_info = "\nTASK SUMMARY\n"

    if not tasks:
        task_info += "No tasks have been created yet.\n"

    for task in tasks:
        task_info += f"""
Task: {task.task_name}
Deadline: {_date(task.deadline)}
Status: {task.status}
Priority: {task.priority}
"""

    # --------------------------------------------------
    # VENUE BOOKINGS
    # --------------------------------------------------

    venue_bookings = db.query(
        VenueBooking,
        Venue
    ).join(
        Venue,
        VenueBooking.venue_id == Venue.id
    ).filter(
        VenueBooking.wedding_id == wedding_id
    ).all()

    venue_info = "\nVENUE BOOKINGS\n"

    if not venue_bookings:
        venue_info += "No venue bookings found.\n"

    for booking, venue in venue_bookings:
        venue_info += f"""
Venue: {venue.name}
Location: {venue.location}
Booking date: {_date(booking.booking_date)}
Requested price: {_money(booking.requested_price)}
Booking status: {booking.booking_status}
"""

    # --------------------------------------------------
    # VENDOR BOOKINGS
    # --------------------------------------------------

    vendor_bookings = db.query(
        VendorBooking,
        Vendor
    ).join(
        Vendor,
        VendorBooking.vendor_id == Vendor.id
    ).filter(
        VendorBooking.wedding_id == wedding_id
    ).all()

    vendor_info = "\nVENDOR BOOKINGS\n"

    if not vendor_bookings:
        vendor_info += "No vendor bookings found.\n"

    for booking, vendor in vendor_bookings:
        vendor_info += f"""
Vendor: {vendor.name}
Category: {vendor.category}
Agreed price: {_money(booking.agreed_price)}
Booking date: {_date(booking.booking_date)}
Status: {booking.booking_status}
"""

    return (
        profile_info
        + budget_info
        + guest_info
        + event_info
        + task_info
        + venue_info
        + vendor_info
    )


def get_database_context(user):
    """
    Main entry point for the chatbot database integration.
    This function only reads existing database records.
    """

    if not user or not user.get("id"):
        return "No authenticated user information is available."

    role = str(user.get("role", "")).lower()

    db = SessionLocal()

    try:

        if role == "admin":
            return get_admin_database_context(db)

        if role == "couple":
            return get_couple_database_context(
                db,
                user["id"]
            )

        return "Database access is not authorized for this role."

    finally:
        db.close()
