"""
Configuration settings for the Recipe API.
Supports environment-specific configurations (development, production, testing).
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""

    
    APP_NAME: str = "Recipe API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development" 
    DEBUG: bool = True

   
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/recipes_db"
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20

    
    API_PREFIX: str = "/api"
    
    
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:8080",
    ]
    ALLOW_CREDENTIALS: bool = True
    ALLOW_METHODS: list[str] = ["*"]
    ALLOW_HEADERS: list[str] = ["*"]

    
    DEFAULT_PAGE_SIZE: int = 10
    MAX_PAGE_SIZE: int = 100

    
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True



settings = Settings()
