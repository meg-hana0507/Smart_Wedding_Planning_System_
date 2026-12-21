
# ============================================================
# SMART WEDDING PLANNING ASSISTANT
# CENTRAL CHATBOT SERVICE
# ============================================================

from backend.chatbot.intent_handler import identify_intent

from backend.chatbot.module_handlers.profile_handler import (
    handle_profile_question
)

from backend.chatbot.module_handlers.venue_handler import (
    handle_venue_question
)

from backend.chatbot.module_handlers.budget_handler import (
    handle_budget_question
)

from backend.chatbot.module_handlers.guest_handler import (
    handle_guest_question
)

from backend.chatbot.module_handlers.event_handler import (
    handle_event_question
)


# ============================================================
# GENERAL RESPONSES
# ============================================================

def handle_general_question(message: str):

    intent = identify_intent(message)

    if intent["intent"] == "greeting":

        return (
            "Hello! Welcome to your Smart Wedding Planning Assistant! 💍\n\n"
            "I can help you manage all aspects of your wedding."
        )

    elif intent["intent"] == "help":

        return (
            "I am your Smart Wedding Planning Assistant.\n\n"
            "I can help you with these five modules:\n\n"
            "1. Wedding Profile\n"
            "2. Venue and Vendor Management\n"
            "3. Budget and Expense Management\n"
            "4. Guest and Invitation Management\n"
            "5. Event and Task Management\n\n"
            "Ask me anything about your wedding!"
        )

    elif intent["intent"] == "overall_summary":

        return get_overall_summary()

    else:

        return (
            "I'm here to help with your wedding planning!\n\n"
            "You can ask me about:\n"
            "- Wedding profile\n"
            "- Venues and vendors\n"
            "- Budget and expenses\n"
            "- Guests and invitations\n"
            "- Events and tasks\n\n"
            "What would you like to know?"
        )


# ============================================================
# OVERALL WEDDING SUMMARY
# ============================================================

def get_overall_summary():

    from backend.chatbot.module_handlers.profile_handler import (
        wedding_profile
    )

    from backend.chatbot.module_handlers.venue_handler import (
        venue_data
    )

    from backend.chatbot.module_handlers.budget_handler import (
        get_budget_summary
    )

    from backend.chatbot.module_handlers.guest_handler import (
        get_guest_summary
    )

    from backend.chatbot.module_handlers.event_handler import (
        get_event_summary,
        get_task_summary
    )

    budget = get_budget_summary()
    guests = get_guest_summary()
    events = get_event_summary()
    tasks = get_task_summary()

    return (
        "YOUR WEDDING PLANNING SUMMARY 💍\n\n"

        "WEDDING PROFILE\n"
        f"Bride: {wedding_profile['bride_name']}\n"
        f"Groom: {wedding_profile['groom_name']}\n"
        f"Date: {wedding_profile['wedding_date']}\n"
        f"Location: {wedding_profile['location']}\n\n"

        "VENUE\n"
        f"Venue: {venue_data['venue_name']}\n"
        f"Booking: {venue_data['booking_status']}\n\n"

        "BUDGET\n"
        f"Total: ₹{budget['total_budget']:,}\n"
        f"Paid: ₹{budget['total_paid']:,}\n"
        f"Remaining: ₹{budget['remaining_amount']:,}\n\n"

        "GUESTS\n"
        f"Total: {guests['total_guests']}\n"
        f"Confirmed: {guests['confirmed']}\n"
        f"Pending: {guests['pending']}\n\n"

        "EVENTS AND TASKS\n"
        f"Total Events: {events['total_events']}\n"
        f"Completed Tasks: {tasks['completed_tasks']}\n"
        f"Pending Tasks: {tasks['pending_tasks']}"
    )


# ============================================================
# MAIN CHATBOT FUNCTION
# ============================================================

def process_chat_message(message: str):

    if not message or not message.strip():

        return {
            "success": False,
            "module": "general",
            "reply": "Please enter a question."
        }

    # Identify the user's intent
    intent_result = identify_intent(message)

    module = intent_result["module"]

    # Route to the appropriate module
    if module == "profile":

        reply = handle_profile_question(message)

    elif module == "venue":

        reply = handle_venue_question(message)

    elif module == "budget":

        reply = handle_budget_question(message)

    elif module == "guest":

        reply = handle_guest_question(message)

    elif module == "event":

        reply = handle_event_question(message)

    else:

        reply = handle_general_question(message)

    return {
        "success": True,
        "module": module,
        "intent": intent_result["intent"],
        "reply": reply
    }


# ============================================================
# LOCAL TESTING
# ============================================================

if __name__ == "__main__":

    print("SMART WEDDING PLANNING ASSISTANT")
    print("Type 'exit' to stop.\n")

    while True:

        user_message = input("You: ")

        if user_message.lower().strip() == "exit":
            print("Assistant: Goodbye! 💍")
            break

        response = process_chat_message(user_message)

        print("\nAssistant:", response["reply"])
        print("Module:", response["module"])
        print()
