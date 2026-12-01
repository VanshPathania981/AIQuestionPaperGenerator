from app.database.connection import engine
from app.database.base import Base

# Import models so SQLAlchemy registers them
from app.database import models


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    create_tables()