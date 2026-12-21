
# ============================================================
# MODULE 1 - WEDDING PROFILE HANDLER
# ============================================================

# Temporary sample data
# Later we will connect this with the actual database.

wedding_profile = {
    "bride_name": "Ananya",
    "groom_name": "Arun",
    "wedding_date": "2027-02-14",
    "location": "Chennai, Tamil Nadu",
    "total_budget": 1000000
}


def get_profile_details():

    return (
        "Here are your wedding profile details:\n\n"
        f"Bride Name: {wedding_profile['bride_name']}\n"
        f"Groom Name: {wedding_profile['groom_name']}\n"
        f"Wedding Date: {wedding_profile['wedding_date']}\n"
        f"Location: {wedding_profile['location']}\n"
        f"Total Budget: ₹{wedding_profile['total_budget']:,}"
    )


def handle_profile_question(message: str):

    message = message.lower()

    if "bride" in message:
        return (
            f"The bride's name is "
            f"{wedding_profile['bride_name']}."
        )

    elif "groom" in message:
        return (
            f"The groom's name is "
            f"{wedding_profile['groom_name']}."
        )

    elif "date" in message:
        return (
            f"Your wedding date is "
            f"{wedding_profile['wedding_date']}."
        )

    elif "location" in message or "where" in message:
        return (
            f"Your wedding location is "
            f"{wedding_profile['location']}."
        )

    elif "budget" in message:
        return (
            f"Your wedding profile budget is "
            f"₹{wedding_profile['total_budget']:,}."
        )

    else:
        return get_profile_details()
