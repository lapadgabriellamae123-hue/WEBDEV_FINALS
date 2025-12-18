# back_files/database.py
from sqlmodel import create_engine, SQLModel
from models import User, Post, Comment # Import all models for table creation

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

# Connect arguments needed for SQLite to work with concurrent access
engine = create_engine(sqlite_url, echo=True, connect_args={"check_same_thread": False})

def create_db_and_tables():
    """Initializes the database and creates tables if they don't exist."""
    SQLModel.metadata.create_all(engine)

def get_session():
    """Dependency to provide a database session for FastAPI endpoints."""
    from sqlmodel import Session
    with Session(engine) as session:
        yield session