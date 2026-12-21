
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from modules.ui.theme import apply_wedding_theme

# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(title="Smart Wedding Planning System API")


# ============================================================
# CORS CONFIGURATION
# ============================================================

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


# ============================================================
# MODULE 3 - BUDGET & EXPENSE MANAGEMENT
# ============================================================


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


# ============================================================
# MODULE 3 - BUDGET API ENDPOINTS
# ============================================================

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


# ============================================================
# MODULE 3 - CHATBOT REQUEST MODEL
# ============================================================

class ChatRequest(BaseModel):
    message: str


# ============================================================
# MODULE 3 - WEDDING CHATBOT API
# ============================================================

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
    if message in [
        "hi",
        "hello",
        "hey",
        "good morning",
        "good evening"
    ]:

        reply = (
            "Hello! Welcome to your Wedding Planning Assistant! 💍\n"
            "I can help you manage your budget, expenses and payments."
        )

    # Payment History
    elif (
        "payment history" in message
        or "payment details" in message
    ):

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
                expense["expense_name"]
                if expense
                else "Unknown Expense"
            )

            details.append(
                f'{expense_name}: ₹{payment["paid_amount"]:,} | '
                f'{payment["payment_mode"]} | '
                f'{payment["payment_date"]}'
            )

        reply = (
            "Your payment history:\n" + "\n".join(details)
            if details
            else "No payment records are available."
        )

    # Partially Paid Expenses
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
            if items
            else "No partially paid expenses."
        )

    # Unpaid Expenses
    elif "unpaid" in message:

        items = [
            item for item in expense_db
            if item["payment_status"] == "Unpaid"
        ]

        reply = (
            "Your unpaid expenses:\n" +
            "\n".join(
                f'{item["expense_name"]}: '
                f'₹{item["total_amount"]:,}'
                for item in items
            )
            if items
            else "You have no unpaid expenses."
        )

    # Category-wise Budget
    elif (
        "breakdown" in message
        or "category" in message
    ):

        details = "\n".join(
            f'{item["category"]}: ₹{item["amount"]:,}'
            for item in budget_db
        )

        reply = (
            f"Your budget breakdown:\n{details}\n"
            f"Total Budget: ₹{total_budget:,}"
        )

    # Remaining Amount
    elif "remaining" in message:

        reply = (
            f"Your total remaining payment is "
            f"₹{remaining_amount:,}."
        )

    # Paid Amount
    elif (
        "paid" in message
        or "payment made" in message
    ):

        reply = f"You have paid ₹{total_paid:,} so far."

    # Total Budget
    elif (
        "budget" in message
        or "total amount" in message
    ):

        reply = (
            f"Your total allocated wedding budget "
            f"is ₹{total_budget:,}."
        )

    # Total Expenses
    elif "expense" in message:

        reply = (
            f"Your total recorded expenses are "
            f"₹{total_expenses:,}."
        )

    # Budget Suggestions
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
            f"Your current remaining payments are "
            f"₹{remaining_amount:,}."
        )

    # Default Help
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


# ============================================================
# MODULE 4 - ATTENDEES MANAGEMENT
# SMART WEDDING PLANNING SYSTEM
# ============================================================


# ---------------- MODULE 4 IMPORTS ----------------

from modules.attendees.attendees import (
    create_wedding,
    get_wedding
)

from modules.attendees.guest import (
    add_guest,
    get_guests
)

from modules.attendees.invitation import (
    create_invitation,
    get_all_invitations,
    get_rsvp_summary
)


# ============================================================
# MODULE 4 - REQUEST MODELS
# ============================================================

class WeddingCreate(BaseModel):

    user_id: int
    bride_name: str
    groom_name: str
    wedding_date: str
    location: str
    total_budget: float


class GuestCreate(BaseModel):

    user_id: int
    wedding_id: int
    name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    category: str = "General"
    food_preference: str = "Standard"


class InvitationCreate(BaseModel):

    user_id: int
    wedding_id: int
    guest_id: int


# ============================================================
# MODULE 4 - WEDDING PROFILE API
# ============================================================

# Create Wedding Profile

@app.post("/attendees/wedding")
def create_wedding_profile(data: WeddingCreate):

    success, result = create_wedding(
        data.user_id,
        data.bride_name,
        data.groom_name,
        data.wedding_date,
        data.location,
        data.total_budget
    )

    if not success:

        raise HTTPException(
            status_code=400,
            detail=result
        )

    return {
        "success": True,
        "message": "Wedding profile created successfully",
        "data": result
    }


# View Wedding Profile

@app.get("/attendees/wedding")
def view_wedding_profile(user_id: int):

    success, result = get_wedding(user_id)

    if not success:

        raise HTTPException(
            status_code=404,
            detail=result
        )

    return {
        "success": True,
        "data": result
    }


# ============================================================
# MODULE 4 - GUEST MANAGEMENT API
# ============================================================

# Add Guest

@app.post("/attendees/guests")
def create_guest(data: GuestCreate):

    success, result = add_guest(
        data.user_id,
        data.wedding_id,
        data.name,
        data.phone,
        data.email,
        data.category,
        data.food_preference
    )

    if not success:

        raise HTTPException(
            status_code=400,
            detail=result
        )

    return {
        "success": True,
        "message": "Guest added successfully",
        "data": result
    }


# View All Guests

@app.get("/attendees/guests")
def view_guests(
    user_id: int,
    wedding_id: int
):

    success, result = get_guests(
        user_id,
        wedding_id
    )

    if not success:

        raise HTTPException(
            status_code=400,
            detail=result
        )

    return {
        "success": True,
        "total_guests": len(result),
        "data": result
    }


# ============================================================
# MODULE 4 - INVITATION MANAGEMENT API
# ============================================================

# Create Invitation

@app.post("/attendees/invitations")
def add_invitation(data: InvitationCreate):

    success, result = create_invitation(
        data.user_id,
        data.wedding_id,
        data.guest_id
    )

    if not success:

        raise HTTPException(
            status_code=400,
            detail=result
        )

    return {
        "success": True,
        "message": "Invitation created successfully",
        "data": result
    }


# View Invitations and RSVP Summary

@app.get("/attendees/invitations")
def view_invitations(
    user_id: int,
    wedding_id: int
):

    success, invitations = get_all_invitations(
        user_id,
        wedding_id
    )

    if not success:

        raise HTTPException(
            status_code=400,
            detail=invitations
        )

    summary_success, summary = get_rsvp_summary(
        user_id,
        wedding_id
    )

    if not summary_success:

        raise HTTPException(
            status_code=400,
            detail=summary
        )

    return {
        "success": True,
        "invitations": invitations,
        "rsvp_summary": summary
    }


# ============================================================
# ROOT API
# ============================================================

@app.get("/")
def home():

    return {
        "message": "Smart Wedding Planning System API is running",
        "modules": [
            "Module 3 - Budget and Expense Management",
            "Module 4 - Attendees Management"
        ]
    }

apply_wedding_theme()