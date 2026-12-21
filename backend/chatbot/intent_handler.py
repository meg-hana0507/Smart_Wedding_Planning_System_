
# ============================================================
# SMART WEDDING PLANNING ASSISTANT
# INTENT HANDLER
# ============================================================

def identify_intent(message: str) -> dict:
    """
    Identify the wedding module related to the user's question.
    """

    message = message.lower().strip()

    # --------------------------------------------------------
    # GENERAL QUESTIONS
    # --------------------------------------------------------

    if message in ["hi", "hello", "hey", "good morning", "good evening"]:
        return {
            "module": "general",
            "intent": "greeting"
        }

    if any(word in message for word in [
        "help", "what can you do", "features"
    ]):
        return {
            "module": "general",
            "intent": "help"
        }

    if any(word in message for word in [
        "overall summary",
        "wedding summary",
        "planning status",
        "overall status"
    ]):
        return {
            "module": "general",
            "intent": "overall_summary"
        }

    # --------------------------------------------------------
    # MODULE 1 - WEDDING PROFILE
    # --------------------------------------------------------

    if any(word in message for word in [
        "bride",
        "groom",
        "wedding date",
        "wedding location",
        "my profile",
        "wedding profile",
        "wedding details"
    ]):
        return {
            "module": "profile",
            "intent": "profile_details"
        }

    # --------------------------------------------------------
    # MODULE 2 - VENUE AND VENDOR
    # --------------------------------------------------------

    if any(word in message for word in [
        "venue",
        "hall",
        "location booking",
        "vendor",
        "catering",
        "decoration",
        "photography",
        "photographer",
        "makeup artist"
    ]):
        return {
            "module": "venue",
            "intent": "venue_vendor_details"
        }

    # --------------------------------------------------------
    # MODULE 3 - BUDGET AND EXPENSES
    # --------------------------------------------------------

    if any(word in message for word in [
        "budget",
        "expense",
        "payment",
        "paid",
        "remaining amount",
        "unpaid",
        "cost",
        "spending"
    ]):
        return {
            "module": "budget",
            "intent": "budget_details"
        }

    # --------------------------------------------------------
    # MODULE 4 - GUEST AND INVITATION
    # --------------------------------------------------------

    if any(word in message for word in [
        "guest",
        "invitation",
        "invite",
        "rsvp",
        "attending",
        "confirmed",
        "not attending",
        "guest list"
    ]):
        return {
            "module": "guest",
            "intent": "guest_details"
        }

    # --------------------------------------------------------
    # MODULE 5 - EVENT AND TASK MANAGEMENT
    # --------------------------------------------------------

    if any(word in message for word in [
        "event",
        "schedule",
        "task",
        "reminder",
        "pending task",
        "completed task",
        "wedding ceremony",
        "timeline"
    ]):
        return {
            "module": "event",
            "intent": "event_details"
        }

    # --------------------------------------------------------
    # UNKNOWN QUESTION
    # --------------------------------------------------------

    return {
        "module": "general",
        "intent": "unknown"
    }


# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":

    questions = [
        "When is my wedding?",
        "Show my venue details",
        "How much budget is remaining?",
        "How many guests confirmed?",
        "What events are scheduled?",
        "Give me an overall wedding summary"
    ]

    for question in questions:

        result = identify_intent(question)

        print("\nQuestion:", question)
        print("Module:", result["module"])
        print("Intent:", result["intent"])
