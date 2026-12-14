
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
