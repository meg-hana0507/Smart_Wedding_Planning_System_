
from database.connection import SessionLocal
from database.models import BudgetCategory, Expense


# ============================================================
# VALIDATION
# ============================================================

def _normalize_name(name):
    return " ".join(name.split()).casefold()


def _validate_category(category_name, allocated_amount):
    if not category_name or not category_name.strip():
        raise ValueError("Category name cannot be empty.")

    if allocated_amount < 0:
        raise ValueError("Allocated budget cannot be negative.")


def _validate_expense(amount):
    if amount <= 0:
        raise ValueError("Expense amount must be greater than zero.")


def _check_duplicate_category(
    db,
    wedding_id,
    category_name,
    exclude_category_id=None,
):
    categories = db.query(BudgetCategory).filter(
        BudgetCategory.wedding_id == wedding_id
    ).all()

    normalized_name = _normalize_name(category_name)

    for category in categories:
        if (
            exclude_category_id is not None
            and category.id == exclude_category_id
        ):
            continue

        if _normalize_name(category.category_name) == normalized_name:
            raise ValueError(
                f"Budget category '{category.category_name}' already exists!"
            )


def _validate_category_budget(db, category_id, allocated_amount):
    spent = db.query(Expense).filter(
        Expense.category_id == category_id
    ).all()

    total_spent = sum(expense.amount for expense in spent)

    if allocated_amount < total_spent:
        raise ValueError(
            f"Cannot set budget below existing expenses. "
            f"Already spent: ₹{total_spent:,.2f}"
        )


# ============================================================
# BUDGET CATEGORY MANAGEMENT
# ============================================================

def get_budget_categories(wedding_id):
    db = SessionLocal()

    try:
        return (
            db.query(BudgetCategory)
            .filter(BudgetCategory.wedding_id == wedding_id)
            .order_by(BudgetCategory.category_name.asc())
            .all()
        )

    finally:
        db.close()


def get_budget_category_by_id(category_id, wedding_id):
    db = SessionLocal()

    try:
        return db.query(BudgetCategory).filter(
            BudgetCategory.id == category_id,
            BudgetCategory.wedding_id == wedding_id,
        ).first()

    finally:
        db.close()


def add_budget_category(wedding_id, category_name, allocated_amount):
    _validate_category(category_name, allocated_amount)

    db = SessionLocal()

    try:
        _check_duplicate_category(
            db,
            wedding_id,
            category_name,
        )

        category = BudgetCategory(
            wedding_id=wedding_id,
            category_name=" ".join(category_name.split()),
            allocated_amount=allocated_amount,
        )

        db.add(category)
        db.commit()
        db.refresh(category)

        return category.id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def update_budget_category(
    category_id,
    wedding_id,
    category_name,
    allocated_amount,
):
    _validate_category(category_name, allocated_amount)

    db = SessionLocal()

    try:
        category = db.query(BudgetCategory).filter(
            BudgetCategory.id == category_id,
            BudgetCategory.wedding_id == wedding_id,
        ).first()

        if not category:
            raise ValueError("Budget category not found.")

        _check_duplicate_category(
            db,
            wedding_id,
            category_name,
            exclude_category_id=category_id,
        )

        _validate_category_budget(
            db,
            category_id,
            allocated_amount,
        )

        category.category_name = " ".join(category_name.split())
        category.allocated_amount = allocated_amount

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def delete_budget_category(category_id, wedding_id):
    db = SessionLocal()

    try:
        category = db.query(BudgetCategory).filter(
            BudgetCategory.id == category_id,
            BudgetCategory.wedding_id == wedding_id,
        ).first()

        if not category:
            raise ValueError("Budget category not found.")

        existing_expenses = db.query(Expense).filter(
            Expense.category_id == category_id
        ).first()

        if existing_expenses:
            raise ValueError(
                "This category contains expenses. "
                "Delete or move those expenses before deleting the category."
            )

        db.delete(category)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ============================================================
# EXPENSE MANAGEMENT
# ============================================================

def get_expenses(wedding_id):
    db = SessionLocal()

    try:
        return (
            db.query(Expense)
            .filter(Expense.wedding_id == wedding_id)
            .order_by(Expense.expense_date.desc(), Expense.id.desc())
            .all()
        )

    finally:
        db.close()


def get_expense_by_id(expense_id, wedding_id):
    db = SessionLocal()

    try:
        return db.query(Expense).filter(
            Expense.id == expense_id,
            Expense.wedding_id == wedding_id,
        ).first()

    finally:
        db.close()


def add_expense(
    wedding_id,
    category_id,
    description,
    amount,
    expense_date=None,
):
    _validate_expense(amount)

    db = SessionLocal()

    try:
        category = db.query(BudgetCategory).filter(
            BudgetCategory.id == category_id,
            BudgetCategory.wedding_id == wedding_id,
        ).first()

        if not category:
            raise ValueError("Selected budget category does not exist.")

        expense = Expense(
            wedding_id=wedding_id,
            category_id=category_id,
            description=description.strip() if description else None,
            amount=amount,
            expense_date=expense_date,
        )

        db.add(expense)
        db.commit()
        db.refresh(expense)

        return expense.id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def update_expense(
    expense_id,
    wedding_id,
    category_id,
    description,
    amount,
    expense_date=None,
):
    _validate_expense(amount)

    db = SessionLocal()

    try:
        expense = db.query(Expense).filter(
            Expense.id == expense_id,
            Expense.wedding_id == wedding_id,
        ).first()

        if not expense:
            raise ValueError("Expense not found.")

        category = db.query(BudgetCategory).filter(
            BudgetCategory.id == category_id,
            BudgetCategory.wedding_id == wedding_id,
        ).first()

        if not category:
            raise ValueError("Selected budget category does not exist.")

        expense.category_id = category_id
        expense.description = description.strip() if description else None
        expense.amount = amount
        expense.expense_date = expense_date

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def delete_expense(expense_id, wedding_id):
    db = SessionLocal()

    try:
        expense = db.query(Expense).filter(
            Expense.id == expense_id,
            Expense.wedding_id == wedding_id,
        ).first()

        if not expense:
            raise ValueError("Expense not found.")

        db.delete(expense)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


# ============================================================
# BUDGET SUMMARY
# ============================================================

def get_budget_summary(wedding_id):
    db = SessionLocal()

    try:
        categories = db.query(BudgetCategory).filter(
            BudgetCategory.wedding_id == wedding_id
        ).all()

        expenses = db.query(Expense).filter(
            Expense.wedding_id == wedding_id
        ).all()

        total_budget = sum(
            category.allocated_amount for category in categories
        )

        total_spent = sum(
            expense.amount for expense in expenses
        )

        return {
            "total_budget": total_budget,
            "total_spent": total_spent,
            "remaining_budget": total_budget - total_spent,
            "total_categories": len(categories),
            "total_expenses": len(expenses),
        }

    finally:
        db.close()
