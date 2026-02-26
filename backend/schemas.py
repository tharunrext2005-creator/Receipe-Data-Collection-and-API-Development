"""
Pydantic schemas for request/response validation.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class RecipeBase(BaseModel):
    """Base recipe schema with common fields."""
    cuisine: str = Field(..., min_length=1, max_length=100)
    title: str = Field(..., min_length=1, max_length=500)
    rating: Optional[float] = Field(None, ge=0, le=5)
    prep_time: Optional[int] = Field(None, ge=0)
    cook_time: Optional[int] = Field(None, ge=0)
    total_time: Optional[int] = Field(None, ge=0)
    description: Optional[str] = None
    nutrients: Optional[Dict[str, Any]] = None
    serves: Optional[str] = Field(None, max_length=50)


class RecipeCreate(RecipeBase):
    """Schema for creating a new recipe."""
    pass


class Recipe(RecipeBase):
    """Schema for recipe responses."""
    id: int

    class Config:
        from_attributes = True  # SQLAlchemy compatibility


class RecipeListResponse(BaseModel):
    """Paginated response format for recipe list."""
    page: int = Field(..., ge=1)
    limit: int = Field(..., ge=1)
    total: int = Field(..., ge=0)
    data: List[Recipe]


class RecipeSearchParams(BaseModel):
    """Query parameters for recipe search."""
    title: Optional[str] = None
    cuisine: Optional[str] = None
    rating_min: Optional[float] = Field(None, ge=0, le=5)
    rating_max: Optional[float] = Field(None, ge=0, le=5)
    rating_eq: Optional[float] = Field(None, ge=0, le=5)
    total_time_min: Optional[int] = Field(None, ge=0)
    total_time_max: Optional[int] = Field(None, ge=0)
    total_time_eq: Optional[int] = Field(None, ge=0)
    calories_min: Optional[float] = None
    calories_max: Optional[float] = None
