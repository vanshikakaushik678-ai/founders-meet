from sqlalchemy import text

from app.database.base import Base
from app.database.session import engine
from app.models import *


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("All database tables created successfully!")


def check_database_connection():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT current_database()"))
        return result.scalar_one()


if __name__ == "__main__":
    database_name = check_database_connection()
    print(f"Successfully connected to database: {database_name}")

    create_tables()