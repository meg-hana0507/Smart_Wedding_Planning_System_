from database.connection import engine, Base

# Import models so SQLAlchemy knows about all tables
from database import models


def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database initialization completed successfully!")


if __name__ == "__main__":
    init_db()

    from sqlalchemy import inspect

    inspector = inspect(engine)

    print("\nTables available in database:")

    for table in inspector.get_table_names():
        print("-", table)