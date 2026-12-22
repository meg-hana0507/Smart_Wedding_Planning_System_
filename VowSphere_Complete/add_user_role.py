
from sqlalchemy import text
from database.connection import engine

with engine.begin() as connection:
    columns = connection.execute(
        text("PRAGMA table_info(users)")
    ).fetchall()

    column_names = [column[1] for column in columns]

    if "role" not in column_names:
        connection.execute(
            text(
                "ALTER TABLE users "
                "ADD COLUMN role VARCHAR NOT NULL DEFAULT 'couple'"
            )
        )
        print("Role column added successfully!")
    else:
        print("Role column already exists. No changes made.")
