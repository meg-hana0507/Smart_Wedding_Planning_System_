
import bcrypt

from database.database import SessionLocal
from database.models import User


# =========================================================
# 1. PASSWORD HASHING
# =========================================================

def hash_password(password: str) -> str:

    hashed = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    return hashed.decode("utf-8")


# =========================================================
# 2. PASSWORD VERIFICATION
# =========================================================

def verify_password(
    plain_password: str,
    stored_hash: str
) -> bool:

    try:

        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            stored_hash.encode("utf-8")
        )

    except (ValueError, TypeError):

        return False


# =========================================================
# 3. REGISTER USER
# =========================================================

def register_user(
    name: str,
    email: str,
    password: str
):

    name = name.strip()
    email = email.strip().lower()

    if not name or not email or not password:

        return False, "All fields are required."

    if "@" not in email or "." not in email.split("@")[-1]:

        return False, "Invalid email format."

    if len(password) < 8:

        return False, "Password must contain at least 8 characters."

    db = SessionLocal()

    try:

        existing_user = db.query(User).filter_by(
            email=email
        ).first()

        if existing_user:

            return False, "Email already registered."

        new_user = User(
            name=name,
            email=email,
            password_hash=hash_password(password)
        )

        db.add(new_user)
        db.commit()

        return True, "User registered successfully."

    except Exception:

        db.rollback()

        return False, "Registration failed. Please try again."

    finally:

        db.close()


# =========================================================
# 4. LOGIN USER
# =========================================================

def login_user(email: str, password: str):

    email = email.strip().lower()

    if not email or not password:

        return False, "Email and password are required."

    db = SessionLocal()

    try:

        user = db.query(User).filter_by(
            email=email
        ).first()

        if user and verify_password(
            password,
            user.password_hash
        ):

            return True, {
                "id": user.id,
                "name": user.name,
                "email": user.email
            }

        return False, "Invalid email or password."

    finally:

        db.close()
