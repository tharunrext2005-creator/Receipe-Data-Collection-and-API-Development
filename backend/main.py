"""
FastAPI backend for Recipe API.
Production-ready with proper error handling, pagination, and search capabilities.
"""

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional
import logging

from database import get_db, engine, Base
from models import Recipe
from schemas import RecipeListResponse, Recipe as RecipeSchema, RecipeSearchParams


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Recipe API",
    description="Production-ready API for recipe management and search",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)





@app.get("/api/recipes", response_model=RecipeListResponse, tags=["Recipes"])
async def get_recipes(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    limit: int = Query(10, ge=1, le=100, description="Number of items per page"),
    db: Session = Depends(get_db)
):
    """
    Get paginated list of recipes sorted by rating (descending).
    
    Query Parameters:
    - page: Page number (default: 1)
    - limit: Items per page (default: 10, max: 100)
    """
    try:
       
        offset = (page - 1) * limit

        
        total = db.query(Recipe).count()

        
        recipes = (
            db.query(Recipe)
            .order_by(Recipe.rating.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )

        return RecipeListResponse(
            page=page,
            limit=limit,
            total=total,
            data=[RecipeSchema.model_validate(recipe) for recipe in recipes]
        )
    except Exception as e:
        logger.error(f"Error fetching recipes: {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching recipes")


@app.get("/api/recipes/search", response_model=RecipeListResponse, tags=["Recipes"])
async def search_recipes(
    title: Optional[str] = Query(None, description="Partial match on recipe title"),
    cuisine: Optional[str] = Query(None, description="Exact match on cuisine"),
    rating_min: Optional[float] = Query(None, ge=0, le=5, description="Minimum rating"),
    rating_max: Optional[float] = Query(None, ge=0, le=5, description="Maximum rating"),
    rating_eq: Optional[float] = Query(None, ge=0, le=5, description="Exact rating"),
    total_time_min: Optional[int] = Query(None, ge=0, description="Minimum total time (minutes)"),
    total_time_max: Optional[int] = Query(None, ge=0, description="Maximum total time (minutes)"),
    total_time_eq: Optional[int] = Query(None, ge=0, description="Exact total time (minutes)"),
    calories_min: Optional[float] = Query(None, description="Minimum calories"),
    calories_max: Optional[float] = Query(None, description="Maximum calories"),
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    limit: int = Query(10, ge=1, le=100, description="Number of items per page"),
    db: Session = Depends(get_db)
):
    """
    Advanced search for recipes with multiple filter options.
    
    Supports:
    - Title: Partial string match (case-insensitive)
    - Cuisine: Exact match
    - Rating: Min, max, or exact value
    - Total Time: Min, max, or exact value (in minutes)
    - Calories: Min and max values from nutrients JSON
    - Pagination: page and limit parameters
    """
    try:
        
        query = db.query(Recipe)

        
        if title:
            query = query.filter(Recipe.title.ilike(f"%{title}%"))

        if cuisine:
            query = query.filter(Recipe.cuisine == cuisine)

        if rating_eq is not None:
            query = query.filter(Recipe.rating == rating_eq)
        else:
            if rating_min is not None:
                query = query.filter(Recipe.rating >= rating_min)
            if rating_max is not None:
                query = query.filter(Recipe.rating <= rating_max)

        if total_time_eq is not None:
            query = query.filter(Recipe.total_time == total_time_eq)
        else:
            if total_time_min is not None:
                query = query.filter(Recipe.total_time >= total_time_min)
            if total_time_max is not None:
                query = query.filter(Recipe.total_time <= total_time_max)

        
        if calories_min is not None or calories_max is not None:
            
            from sqlalchemy import cast, Float as SQLFloat
            from sqlalchemy.dialects.postgresql import JSON

            if calories_min is not None and calories_max is not None:
                query = query.filter(
                    cast(Recipe.nutrients['calories'].astext, SQLFloat) >= calories_min,
                    cast(Recipe.nutrients['calories'].astext, SQLFloat) <= calories_max
                )
            elif calories_min is not None:
                query = query.filter(
                    cast(Recipe.nutrients['calories'].astext, SQLFloat) >= calories_min
                )
            elif calories_max is not None:
                query = query.filter(
                    cast(Recipe.nutrients['calories'].astext, SQLFloat) <= calories_max
                )

        
        total = query.count()

        
        offset = (page - 1) * limit
        recipes = query.order_by(
            Recipe.rating.desc()
        ).offset(offset).limit(limit).all()

        return RecipeListResponse(
            page=page,
            limit=limit,
            total=total,
            data=[RecipeSchema.model_validate(recipe) for recipe in recipes]
        )
    except Exception as e:
        logger.error(f"Error searching recipes: {str(e)}")
        raise HTTPException(status_code=500, detail="Error searching recipes")


# NOTE: single-recipe endpoint removed per request; only list and search endpoints remain


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False
    )
