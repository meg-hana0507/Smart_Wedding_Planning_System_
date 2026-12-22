
import getpass
import bcrypt

from database.connection import SessionLocal
from database.models import User

ADMIN_EMAIL = "admin@gmail.com"
ADMIN_NAME = "Wedding Planner Admin"

db = SessionLocal()

try:
    users = db.query(User).all()

    # Assign roles to existing accounts
    for user in users:
        user.role = "admin" if user.email.lower() == ADMIN_EMAIL else "couple"

    admin = db.query(User).filter(
        User.email == ADMIN_EMAIL
    ).first()

    if admin is None:
        print("\nCreate your VowSphere Admin password.")
        password = getpass.getpass("Enter admin password: ")
        confirm = getpass.getpass("Confirm admin password: ")

        if len(password) < 12:
            raise ValueError("Password must contain at least 12 characters.")

        if len(password.encode("utf-8")) > 72:
            raise ValueError("Password must not exceed 72 bytes.")

        if password != confirm:
            raise ValueError("Passwords do not match.")

        hashed = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        admin = User(
            name=ADMIN_NAME,
            email=ADMIN_EMAIL,
            password_hash=hashed,
            role="admin"
        )
        db.add(admin)

    db.commit()

    print("\nVowSphere accounts configured successfully!")
    for user in db.query(User).order_by(User.id).all():
        print(f"ID: {user.id} | {user.email} | Role: {user.role}")

except Exception as error:
    db.rollback()
    print("\nSetup failed:", error)

finally:
    db.close()
