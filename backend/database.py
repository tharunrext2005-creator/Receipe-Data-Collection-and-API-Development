"""
Database configuration and session management.
Uses SQLAlchemy ORM with SQLite for quick setup (or PostgreSQL for production).
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///recipes.db"  
)


if "sqlite" in DATABASE_URL:
    
    engine = create_engine(
        DATABASE_URL,
        echo=False,
        connect_args={"check_same_thread": False}
    )
else:
  
    engine = create_engine(
        DATABASE_URL,
        echo=False,
        pool_size=10,
        max_overflow=20,
    )

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    """
    Dependency injection function for FastAPI.
    Provides a database session to endpoints.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
