import hashlib
from database.initialize_db import SessionLocal
from database.models import User

# 1. Simple Password Hashing
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, stored_hash: str) -> bool:
    return hash_password(plain_password) == stored_hash


# 2. Register User (Backend)
def register_user(name: str, email: str, password: str):
    if not name or not email or not password:
        return False, "All fields are required"
    if "@" not in email or "." not in email:
        return False, "Invalid email format"
    if len(password) < 6:
        return False, "Password must be at least 6 characters"

    db = SessionLocal()
    if db.query(User).filter_by(email=email).first():
        db.close()
        return False, "Email already registered"

    new_user = User(name=name, email=email, password_hash=hash_password(password))
    db.add(new_user)
    db.commit()
    db.close()
    return True, "User registered successfully"


# 3. Login User (Backend)
def login_user(email: str, password: str):
    db = SessionLocal()
    user = db.query(User).filter_by(email=email).first()
    db.close()

    if user and verify_password(password, user.password_hash):
        return True, {"id": user.id, "name": user.name, "email": user.email}
    return False, "Invalid email or password"