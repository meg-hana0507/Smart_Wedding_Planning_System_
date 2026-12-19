
from fastapi import FastAPI

app = FastAPI()


budget_db = [
    {"id": 1, "category": "Venue", "amount": 50000},
    {"id": 2, "category": "Catering", "amount": 30000},
    {"id": 3, "category": "Photography", "amount": 20000}
]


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
# MODULE 4 - ATTENDEES
# Smart Wedding Planning System
# ============================================================

from fastapi import HTTPException
from pydantic import BaseModel
from typing import Optional

# Import functions from attendees.py
from modules.attendees.attendees import (
    create_wedding,
    get_wedding
)

# Import functions from guest.py
from modules.attendees.guest import (
    add_guest,
    get_guests
)

# Import functions from invitation.py
from modules.attendees.invitation import (
    create_invitation,
    get_all_invitations,
    get_rsvp_summary
)


# ============================================================
# REQUEST MODELS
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
# FILE 1: attendees.py
# ============================================================

# 1. Create Wedding Profile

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
        raise HTTPException(status_code=400, detail=result)

    return {
        "success": True,
        "message": "Wedding profile created successfully",
        "data": result
    }


# 2. View Wedding Profile

@app.get("/attendees/wedding")
def view_wedding_profile(user_id: int):

    success, result = get_wedding(user_id)

    if not success:
        raise HTTPException(status_code=404, detail=result)

    return {
        "success": True,
        "data": result
    }


# ============================================================
# FILE 2: guest.py
# ============================================================

# 3. Add Guest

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
        raise HTTPException(status_code=400, detail=result)

    return {
        "success": True,
        "message": "Guest added successfully",
        "data": result
    }


# 4. View All Guests

@app.get("/attendees/guests")
def view_guests(user_id: int, wedding_id: int):

    success, result = get_guests(
        user_id,
        wedding_id
    )

    if not success:
         raise HTTPException(status_code=400, detail=result)

    return {
        "success": True,
        "total_guests": len(result),
        "data": result
    }


# ============================================================
# FILE 3: invitation.py
# ============================================================

# 5. Create Invitation

@app.post("/attendees/invitations")
def add_invitation(data: InvitationCreate):

    success, result = create_invitation(
        data.user_id,
        data.wedding_id,
        data.guest_id
    )

    if not success:
        raise HTTPException(status_code=400, detail=result)

    return {
        "success": True,
        "message": "Invitation created successfully",
        "data": result
    }


# 6. View Invitations and RSVP Summary

@app.get("/attendees/invitations")
def view_invitations(user_id: int, wedding_id: int):

    success, invitations = get_all_invitations(
        user_id,
        wedding_id
    )

    if not success:
        raise HTTPException(status_code=400, detail=invitations)

    summary_success, summary = get_rsvp_summary(
        user_id,
        wedding_id
    )

    if not summary_success:
        raise HTTPException(status_code=400, detail=summary)

    return {
        "success": True,
        "invitations": invitations,
        "rsvp_summary": summary
    }
