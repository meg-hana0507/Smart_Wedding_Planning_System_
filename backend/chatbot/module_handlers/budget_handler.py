
# ============================================================
# MODULE 3 - BUDGET AND EXPENSE HANDLER
# ============================================================

# Temporary sample data
# Later, connect this with the actual Module 3 database.

budget_data = [
    {
        "id": 1,
        "category": "Venue",
        "amount": 50000
    },
    {
        "id": 2,
        "category": "Catering",
        "amount": 30000
    },
    {
        "id": 3,
        "category": "Photography",
        "amount": 20000
    }
]

expense_data = [
    {
        "id": 1,
        "expense_name": "Marriage Hall Booking",
        "total_amount": 50000,
        "paid_amount": 20000,
        "remaining_amount": 30000,
        "payment_status": "Partially Paid"
    },
    {
        "id": 2,
        "expense_name": "Catering Service",
        "total_amount": 30000,
        "paid_amount": 0,
        "remaining_amount": 30000,
        "payment_status": "Unpaid"
    },
    {
        "id": 3,
        "expense_name": "Photography",
        "total_amount": 20000,
        "paid_amount": 20000,
        "remaining_amount": 0,
        "payment_status": "Paid"
    }
]

payment_data = [
    {
        "expense_id": 1,
        "paid_amount": 10000,
        "payment_date": "2026-12-01",
        "payment_mode": "UPI"
    },
    {
        "expense_id": 1,
        "paid_amount": 10000,
        "payment_date": "2026-12-05",
        "payment_mode": "Cash"
    },
    {
        "expense_id": 3,
        "paid_amount": 20000,
        "payment_date": "2026-12-06",
        "payment_mode": "Bank Transfer"
    }
]


# ============================================================
# CALCULATE BUDGET SUMMARY
# ============================================================

def get_budget_summary():

    total_budget = sum(
        item["amount"] for item in budget_data
    )

    total_expenses = sum(
        item["total_amount"] for item in expense_data
    )

    total_paid = sum(
        item["paid_amount"] for item in expense_data
    )

    remaining_amount = sum(
        item["remaining_amount"] for item in expense_data
    )

    return {
        "total_budget": total_budget,
        "total_expenses": total_expenses,
        "total_paid": total_paid,
        "remaining_amount": remaining_amount
    }


# ============================================================
# CATEGORY-WISE BUDGET
# ============================================================

def get_budget_breakdown():

    details = []

    for item in budget_data:

        details.append(
            f'{item["category"]}: ₹{item["amount"]:,}'
        )

    return "Your category-wise budget:\n\n" + "\n".join(details)


# ============================================================
# EXPENSE DETAILS
# ============================================================

def get_expense_details():

    details = []

    for item in expense_data:

        details.append(
            f'Expense: {item["expense_name"]}\n'
            f'Total: ₹{item["total_amount"]:,}\n'
            f'Paid: ₹{item["paid_amount"]:,}\n'
            f'Remaining: ₹{item["remaining_amount"]:,}\n'
            f'Status: {item["payment_status"]}'
        )

    return "Your expense details:\n\n" + "\n\n".join(details)


# ============================================================
# PAYMENT HISTORY
# ============================================================

def get_payment_history():

    details = []

    for payment in payment_data:

        expense = next(
            (
                item for item in expense_data
                if item["id"] == payment["expense_id"]
            ),
            None
        )

        expense_name = (
            expense["expense_name"]
            if expense else "Unknown Expense"
        )

        details.append(
            f'{expense_name}: ₹{payment["paid_amount"]:,} | '
            f'{payment["payment_mode"]} | '
            f'{payment["payment_date"]}'
        )

    return (
        "Your payment history:\n\n" + "\n".join(details)
        if details else "No payment records available."
    )


# ============================================================
# HANDLE BUDGET QUESTIONS
# ============================================================

def handle_budget_question(message: str):

    message = message.lower().strip()

    summary = get_budget_summary()

    # Category-wise budget
    if "breakdown" in message or "category" in message:

        return get_budget_breakdown()

    # Payment history
    elif "payment history" in message or "payment details" in message:

        return get_payment_history()

    # Unpaid expenses
    elif "unpaid" in message:

        items = [
            item for item in expense_data
            if item["payment_status"] == "Unpaid"
        ]

        if not items:
            return "You have no unpaid expenses."

        return (
            "Your unpaid expenses:\n\n" +
            "\n".join(
                f'{item["expense_name"]}: '
                f'₹{item["total_amount"]:,}'
                for item in items
            )
        )

    # Partially paid expenses
    elif "partially paid" in message:

        items = [
            item for item in expense_data
            if item["payment_status"] == "Partially Paid"
        ]

        if not items:
            return "No partially paid expenses."

        return (
            "Partially paid expenses:\n\n" +
            "\n".join(
                f'{item["expense_name"]}: '
                f'₹{item["paid_amount"]:,} paid, '
                f'₹{item["remaining_amount"]:,} remaining'
                for item in items
            )
        )

    # Remaining amount
    elif "remaining" in message or "pending amount" in message:

        return (
            f'Your remaining payment is '
            f'₹{summary["remaining_amount"]:,}.'
        )

    # Paid amount
    elif "paid" in message:

        return (
            f'You have paid '
            f'₹{summary["total_paid"]:,} so far.'
        )

    # Expense details
    elif "expense" in message:

        return get_expense_details()

    # Total budget
    elif "budget" in message or "total amount" in message:

        return (
            f'Your total allocated wedding budget is '
            f'₹{summary["total_budget"]:,}.'
        )

    # Budget suggestions
    elif any(word in message for word in [
        "suggestion", "save", "tip"
    ]):

        return (
            "Wedding budget suggestions:\n\n"
            "1. Review unpaid expenses.\n"
            "2. Compare vendor quotations.\n"
            "3. Track all payments.\n"
            "4. Avoid unnecessary spending.\n"
            "5. Maintain an emergency reserve."
        )

    # Default response
    else:

        return (
            "I can help you with:\n\n"
            "1. Total budget\n"
            "2. Category-wise budget\n"
            "3. Total paid amount\n"
            "4. Remaining payment\n"
            "5. Unpaid expenses\n"
            "6. Partially paid expenses\n"
            "7. Payment history\n"
            "8. Budget-saving suggestions"
        )
