
# ============================================================
# MODULE 4 - GUEST AND INVITATION HANDLER
# ============================================================

# Temporary sample data
# Later, connect this with the actual Module 4 database.

guest_data = [
    {
        "id": 1,
        "name": "Rahul",
        "category": "Friends",
        "phone": "9876543210",
        "invitation_status": "Sent",
        "rsvp_status": "Confirmed"
    },
    {
        "id": 2,
        "name": "Priya",
        "category": "Family",
        "phone": "9876543211",
        "invitation_status": "Sent",
        "rsvp_status": "Confirmed"
    },
    {
        "id": 3,
        "name": "Karthik",
        "category": "Friends",
        "phone": "9876543212",
        "invitation_status": "Sent",
        "rsvp_status": "Pending"
    },
    {
        "id": 4,
        "name": "Divya",
        "category": "Relatives",
        "phone": "9876543213",
        "invitation_status": "Not Sent",
        "rsvp_status": "Pending"
    },
    {
        "id": 5,
        "name": "Arjun",
        "category": "Friends",
        "phone": "9876543214",
        "invitation_status": "Sent",
        "rsvp_status": "Declined"
    }
]


# ============================================================
# GUEST SUMMARY
# ============================================================

def get_guest_summary():

    total_guests = len(guest_data)

    confirmed = sum(
        1 for guest in guest_data
        if guest["rsvp_status"] == "Confirmed"
    )

    pending = sum(
        1 for guest in guest_data
        if guest["rsvp_status"] == "Pending"
    )

    declined = sum(
        1 for guest in guest_data
        if guest["rsvp_status"] == "Declined"
    )

    invitations_sent = sum(
        1 for guest in guest_data
        if guest["invitation_status"] == "Sent"
    )

    return {
        "total_guests": total_guests,
        "confirmed": confirmed,
        "pending": pending,
        "declined": declined,
        "invitations_sent": invitations_sent
    }


# ============================================================
# GET ALL GUESTS
# ============================================================

def get_all_guests():

    details = []

    for guest in guest_data:

        details.append(
            f'Name: {guest["name"]}\n'
            f'Category: {guest["category"]}\n'
            f'Invitation: {guest["invitation_status"]}\n'
            f'RSVP: {guest["rsvp_status"]}'
        )

    return "Your wedding guest list:\n\n" + "\n\n".join(details)


# ============================================================
# GET CONFIRMED GUESTS
# ============================================================

def get_confirmed_guests():

    confirmed = [
        guest for guest in guest_data
        if guest["rsvp_status"] == "Confirmed"
    ]

    if not confirmed:
        return "No guests have confirmed yet."

    names = "\n".join(
        f'- {guest["name"]}'
        for guest in confirmed
    )

    return (
        f"Confirmed guests ({len(confirmed)}):\n\n{names}"
    )


# ============================================================
# GET PENDING RSVP
# ============================================================

def get_pending_guests():

    pending = [
        guest for guest in guest_data
        if guest["rsvp_status"] == "Pending"
    ]

    if not pending:
        return "There are no pending RSVP responses."

    names = "\n".join(
        f'- {guest["name"]}'
        for guest in pending
    )

    return (
        f"Guests with pending RSVP ({len(pending)}):\n\n{names}"
    )


# ============================================================
# GET DECLINED GUESTS
# ============================================================

def get_declined_guests():

    declined = [
        guest for guest in guest_data
        if guest["rsvp_status"] == "Declined"
    ]

    if not declined:
        return "No guests have declined the invitation."

    names = "\n".join(
        f'- {guest["name"]}'
        for guest in declined
    )

    return (
        f"Guests who declined ({len(declined)}):\n\n{names}"
    )


# ============================================================
# GET GUEST CATEGORY DETAILS
# ============================================================

def get_guest_categories():

    categories = {}

    for guest in guest_data:

        category = guest["category"]

        categories[category] = categories.get(category, 0) + 1

    details = "\n".join(
        f"{category}: {count}"
        for category, count in categories.items()
    )

    return "Guest category breakdown:\n\n" + details


# ============================================================
# HANDLE GUEST QUESTIONS
# ============================================================

def handle_guest_question(message: str):

    message = message.lower().strip()

    summary = get_guest_summary()

    # Confirmed guests
    if "confirmed" in message:

        return get_confirmed_guests()

    # Pending RSVP
    elif "pending" in message:

        return get_pending_guests()

    # Declined guests
    elif "declined" in message or "not attending" in message:

        return get_declined_guests()

    # Guest category
    elif "category" in message or "categories" in message:

        return get_guest_categories()

    # Invitation status
    elif "invitation" in message or "invite" in message:

        return (
            f'Invitations sent: {summary["invitations_sent"]}\n'
            f'Total guests: {summary["total_guests"]}'
        )

    # Total guest count
    elif "count" in message or "how many" in message:

        return (
            f'Total guests: {summary["total_guests"]}\n'
            f'Confirmed: {summary["confirmed"]}\n'
            f'Pending: {summary["pending"]}\n'
            f'Declined: {summary["declined"]}'
        )

    # Full guest list
    elif "guest list" in message or "all guests" in message:

        return get_all_guests()

    # Summary
    elif "guest" in message or "rsvp" in message:

        return (
            "Wedding Guest Summary:\n\n"
            f'Total Guests: {summary["total_guests"]}\n'
            f'Confirmed: {summary["confirmed"]}\n'
            f'Pending: {summary["pending"]}\n'
            f'Declined: {summary["declined"]}\n'
            f'Invitations Sent: {summary["invitations_sent"]}'
        )

    else:

        return (
            "I can help you with:\n\n"
            "1. Total guest count\n"
            "2. Confirmed guests\n"
            "3. Pending RSVP\n"
            "4. Declined invitations\n"
            "5. Guest category breakdown\n"
            "6. Invitation status\n"
            "7. Complete guest list"
        )
