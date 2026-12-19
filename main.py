
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Wedding Planning Assistant API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------- BUDGET DATA ----------------

budget_db = [
    {"id": 1, "category": "Venue", "amount": 50000},
    {"id": 2, "category": "Catering", "amount": 30000},
    {"id": 3, "category": "Photography", "amount": 20000}
]


# ---------------- EXPENSE DATA ----------------

expense_db = [
    {
        "id": 1,
        "budget_id": 1,
        "expense_name": "Marriage Hall Booking",
        "total_amount": 50000,
        "paid_amount": 20000,
        "remaining_amount": 30000,
        "payment_status": "Partially Paid"
    },
    {
        "id": 2,
        "budget_id": 2,
        "expense_name": "Catering Service",
        "total_amount": 30000,
        "paid_amount": 0,
        "remaining_amount": 30000,
        "payment_status": "Unpaid"
    },
    {
        "id": 3,
        "budget_id": 3,
        "expense_name": "Photography",
        "total_amount": 20000,
        "paid_amount": 20000,
        "remaining_amount": 0,
        "payment_status": "Paid"
    }
]


# ---------------- PAYMENT DATA ----------------

payment_db = [
    {
        "id": 1,
        "expense_id": 1,
        "paid_amount": 10000,
        "payment_date": "2026-12-01",
        "payment_mode": "UPI"
    },
    {
        "id": 2,
        "expense_id": 1,
        "paid_amount": 10000,
        "payment_date": "2026-12-05",
        "payment_mode": "Cash"
    },
    {
        "id": 3,
        "expense_id": 3,
        "paid_amount": 20000,
        "payment_date": "2026-12-06",
        "payment_mode": "Bank Transfer"
    }
]


# ---------------- DATA APIS ----------------

@app.get("/budgets")
def get_budgets():
    return budget_db


@app.get("/expenses")
def get_expenses():
    return expense_db


@app.get("/payments")
def get_payments():
    return payment_db


@app.get("/expenses/{expense_id}/payments")
def get_payment_history(expense_id: int):
    return [
        payment for payment in payment_db
        if payment["expense_id"] == expense_id
    ]


# ---------------- CHATBOT REQUEST ----------------

class ChatRequest(BaseModel):
    message: str


# ---------------- CHATBOT API ----------------

@app.post("/chat")
def wedding_chat(request: ChatRequest):

    message = request.message.lower().strip()

    total_budget = sum(
        item["amount"] for item in budget_db
    )

    total_expenses = sum(
        item["total_amount"] for item in expense_db
    )

    total_paid = sum(
        item["paid_amount"] for item in expense_db
    )

    remaining_amount = sum(
        item["remaining_amount"] for item in expense_db
    )

    # Greeting
    if message in ["hi", "hello", "hey", "good morning", "good evening"]:
        reply = (
            "Hello! Welcome to your Wedding Planning Assistant! 💍\n"
            "I can help you manage your budget, expenses and payments."
        )

    # Payment history
    elif "payment history" in message or "payment details" in message:

        details = []

        for payment in payment_db:
            expense = next(
                (
                    item for item in expense_db
                    if item["id"] == payment["expense_id"]
                ),
                None
            )

            expense_name = (
                expense["expense_name"] if expense else "Unknown Expense"
            )

            details.append(
                f'{expense_name}: ₹{payment["paid_amount"]:,} | '
                f'{payment["payment_mode"]} | '
                f'{payment["payment_date"]}'
            )

        reply = (
            "Your payment history:\n" + "\n".join(details)
            if details else "No payment records are available."
        )

    # Partially paid expenses
    elif "partially paid" in message:

        items = [
            item for item in expense_db
            if item["payment_status"] == "Partially Paid"
        ]

        reply = (
            "Partially paid expenses:\n" +
            "\n".join(
                f'{item["expense_name"]}: '
                f'₹{item["paid_amount"]:,} paid, '
                f'₹{item["remaining_amount"]:,} remaining'
                for item in items
            )
            if items else "No partially paid expenses."
        )

    # Unpaid expenses
    elif "unpaid" in message:

        items = [
            item for item in expense_db
            if item["payment_status"] == "Unpaid"
        ]

        reply = (
            "Your unpaid expenses:\n" +
            "\n".join(
                f'{item["expense_name"]}: ₹{item["total_amount"]:,}'
                for item in items
            )
            if items else "You have no unpaid expenses."
        )

    # Category-wise budget
    elif "breakdown" in message or "category" in message:

        details = "\n".join(
            f'{item["category"]}: ₹{item["amount"]:,}'
            for item in budget_db
        )

        reply = (
            f"Your budget breakdown:\n{details}\n"
            f"Total Budget: ₹{total_budget:,}"
        )

    # Remaining amount
    elif "remaining" in message:

        reply = (
            f"Your total remaining payment is ₹{remaining_amount:,}."
        )

    # Paid amount
    elif "paid" in message or "payment made" in message:

        reply = f"You have paid ₹{total_paid:,} so far."

    # Budget
    elif "budget" in message or "total amount" in message:

        reply = (
            f"Your total allocated wedding budget is ₹{total_budget:,}."
        )

    # Expense details
    elif "expense" in message:

        reply = (
            f"Your total recorded expenses are ₹{total_expenses:,}."
        )

    # Suggestions
    elif (
        "suggestion" in message
        or "save" in message
        or "tip" in message
    ):

        reply = (
            "Here are some wedding budget suggestions:\n\n"
            "1. Review unpaid expenses first.\n"
            "2. Compare quotations from multiple vendors.\n"
            "3. Track every payment.\n"
            "4. Avoid unnecessary expenses.\n"
            "5. Keep an emergency reserve.\n\n"
            f"Your current remaining payments are ₹{remaining_amount:,}."
        )

    # Help
    else:

        reply = (
            "I can help you with these questions:\n\n"
            "1. What is my total budget?\n"
            "2. Show my budget breakdown.\n"
            "3. How much have I paid?\n"
            "4. What is my remaining amount?\n"
            "5. Which expenses are unpaid?\n"
            "6. Show partially paid expenses.\n"
            "7. Show my payment history.\n"
            "8. Give me budget-saving suggestions."
        )

    return {"reply": reply}
