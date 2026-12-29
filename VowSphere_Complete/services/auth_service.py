
import bcrypt

from database.connection import SessionLocal
from database.models import User


def register_user(name, email, password):
    """Register a new couple account."""

    name = name.strip()
    email = email.strip().lower()

    if not name or not email or not password:
        return False, "All fields are required."

    if "@" not in email or "." not in email.split("@")[-1]:
        return False, "Please enter a valid email address."

    if len(password.encode("utf-8")) > 72:
        return False, "Password must not exceed 72 bytes."

    db = SessionLocal()

    try:
        existing_user = db.query(User).filter(
            User.email == email
        ).first()

        if existing_user:
            return False, "This email is already registered."

        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        new_user = User(
            name=name,
            email=email,
            password_hash=hashed_password,
            role="couple"
        )

        db.add(new_user)
        db.commit()

        return True, "Registration successful!"

    except Exception:
        db.rollback()
        return False, "Registration failed. Please try again."

    finally:
        db.close()


def login_user(email, password):
    """Verify credentials and return account details."""

    email = email.strip().lower()

    if not email or not password:
        return None

    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.email == email
        ).first()

        if user is None:
            return None

        password_valid = bcrypt.checkpw(
            password.encode("utf-8"),
            user.password_hash.encode("utf-8")
        )

        if password_valid:
            return {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role
            }

        return None

    finally:
        db.close()
