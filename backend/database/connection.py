
import os

from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine

# Load environment variables
ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(ENV_FILE)

# Read database URL
DATABASE_URL = os.getenv("DATABASE_URL")

# Create database engine
engine = create_engine(
    DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://")
)

# Test database connection
try:
    with engine.connect() as connection:
        print("PostgreSQL connected successfully!")

except Exception as error:
    print("Database connection failed:", error)

from database.models import Base

def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    create_tables()
