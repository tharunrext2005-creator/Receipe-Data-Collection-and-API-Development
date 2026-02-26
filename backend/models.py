"""
SQLAlchemy ORM models for Recipe API.
"""

from sqlalchemy import Column, Integer, String, Float, Text, JSON, Index
from database import Base


class Recipe(Base):
    """
    Recipe model representing a recipe in the database.
    """
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    cuisine = Column(String(100), nullable=False)
    title = Column(String(500), nullable=False, index=True)
    rating = Column(Float, nullable=True)
    prep_time = Column(Integer, nullable=True)  
    cook_time = Column(Integer, nullable=True)  
    total_time = Column(Integer, nullable=True) 
    description = Column(Text, nullable=True)
    nutrients = Column(JSON, nullable=True)  
    serves = Column(String(50), nullable=True)

    
    __table_args__ = (
        Index('idx_title_cuisine', 'title', 'cuisine'),
        Index('idx_rating', 'rating'),
    )
