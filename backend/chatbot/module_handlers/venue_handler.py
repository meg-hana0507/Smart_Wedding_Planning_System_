
# ============================================================
# MODULE 2 - VENUE AND VENDOR HANDLER
# ============================================================

# Temporary sample data
# Later, connect this with the actual Module 2 database.

venue_data = {
    "venue_name": "Grand Palace Convention Hall",
    "location": "Chennai, Tamil Nadu",
    "capacity": 1000,
    "booking_status": "Confirmed",
    "booking_amount": 150000
}

vendor_data = [
    {
        "name": "Royal Catering Services",
        "service": "Catering",
        "amount": 80000,
        "status": "Confirmed"
    },
    {
        "name": "Dream Photography",
        "service": "Photography",
        "amount": 45000,
        "status": "Confirmed"
    },
    {
        "name": "Elegant Decorations",
        "service": "Decoration",
        "amount": 60000,
        "status": "Pending"
    }
]


# ============================================================
# GET VENUE DETAILS
# ============================================================

def get_venue_details():

    return (
        "Your wedding venue details:\n\n"
        f"Venue: {venue_data['venue_name']}\n"
        f"Location: {venue_data['location']}\n"
        f"Capacity: {venue_data['capacity']} guests\n"
        f"Booking Status: {venue_data['booking_status']}\n"
        f"Booking Amount: ₹{venue_data['booking_amount']:,}"
    )


# ============================================================
# GET VENDOR DETAILS
# ============================================================

def get_vendor_details():

    details = []

    for vendor in vendor_data:

        details.append(
            f"Vendor: {vendor['name']}\n"
            f"Service: {vendor['service']}\n"
            f"Amount: ₹{vendor['amount']:,}\n"
            f"Status: {vendor['status']}"
        )

    return "Your wedding vendors:\n\n" + "\n\n".join(details)


# ============================================================
# HANDLE VENUE AND VENDOR QUESTIONS
# ============================================================

def handle_venue_question(message: str):

    message = message.lower()

    if any(word in message for word in [
        "vendor",
        "catering",
        "photography",
        "photographer",
        "decoration",
        "makeup"
    ]):

        return get_vendor_details()

    elif "capacity" in message or "guests" in message:

        return (
            f"The venue capacity is "
            f"{venue_data['capacity']} guests."
        )

    elif "booking status" in message:

        return (
            f"Your venue booking status is "
            f"{venue_data['booking_status']}."
        )

    elif "amount" in message or "cost" in message:

        return (
            f"Your venue booking amount is "
            f"₹{venue_data['booking_amount']:,}."
        )

    else:

        return get_venue_details()
