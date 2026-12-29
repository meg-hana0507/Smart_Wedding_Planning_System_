from database.database import engine, SessionLocal
from database.base import Base


def initialize_database():
    import database.models

    Base.metadata.create_all(bind=engine)
    print("Database tables initialized successfully.")


# Alias for backward compatibility
init_db = initialize_database


if __name__ == "__main__":
    initialize_database()