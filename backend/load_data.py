"""
Data loader script for Recipe API.
Reads JSON dataset and loads recipes into PostgreSQL database.
Handles NaN, null, and invalid values safely.
"""

import json
import logging
import math
from pathlib import Path
from typing import Any, Dict, Optional

from database import SessionLocal, engine, Base
from models import Recipe

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def is_null_value(value: Any) -> bool:
    """
    Check if a value should be treated as NULL.
    Handles NaN, None, empty strings, etc.
    """
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def sanitize_value(value: Any, expected_type: type) -> Optional[Any]:
    """
    Sanitize a value for database insertion.
    Converts null values to None and validates types.
    """
    if is_null_value(value):
        return None

    
    if expected_type == int:
        try:
            return int(value) if not is_null_value(value) else None
        except (ValueError, TypeError):
            logger.warning(f"Could not convert {value} to int, setting to NULL")
            return None

    elif expected_type == float:
        try:
            float_val = float(value)
            if math.isnan(float_val):
                return None
            return float_val
        except (ValueError, TypeError):
            logger.warning(f"Could not convert {value} to float, setting to NULL")
            return None

    elif expected_type == str:
        try:
            str_val = str(value).strip()
            return str_val if str_val else None
        except Exception:
            return None

    elif expected_type == dict:
        if isinstance(value, dict):
            return value
        return None

    return value


def process_nutrients(nutrients_data: Any) -> Optional[Dict[str, Any]]:
    """
    Process nutrients JSON field.
    Ensures it's a valid dictionary with sanitized numeric values.
    """
    if is_null_value(nutrients_data):
        return None

    if not isinstance(nutrients_data, dict):
        logger.warning(f"Nutrients data is not a dict: {type(nutrients_data)}")
        return None

    
    cleaned = {}
    for key, value in nutrients_data.items():
        if not is_null_value(value):
            try:
                
                if isinstance(value, (int, float)):
                    if not math.isnan(float(value)):
                        cleaned[key] = float(value)
                else:
                    cleaned[key] = value
            except (ValueError, TypeError):
                cleaned[key] = value

    return cleaned if cleaned else None


def load_recipes_from_json(json_file_path: str) -> None:
    """
    Load recipes from JSON file into PostgreSQL database.
    
    Args:
        json_file_path: Path to US_recipes_null.json file
    """
    
    file_path = Path(json_file_path)
    if not file_path.exists():
        logger.error(f"File not found: {json_file_path}")
        return

    
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)

    
    logger.info(f"Loading recipes from {json_file_path}...")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON file: {e}")
        return
    except Exception as e:
        logger.error(f"Error reading file: {e}")
        return

    
    if isinstance(data, dict):
        recipes_list = data.get('recipes', []) or data.get('data', []) or list(data.values())
    elif isinstance(data, list):
        recipes_list = data
    else:
        logger.error("Invalid JSON structure. Expected list or dict with recipes.")
        return

    logger.info(f"Found {len(recipes_list)} recipes to process")

    
    db = SessionLocal()
    successful = 0
    failed = 0

    try:
        for idx, recipe_data in enumerate(recipes_list, 1):
            try:
                
                recipe = Recipe(
                    cuisine=sanitize_value(recipe_data.get('cuisine'), str),
                    title=sanitize_value(recipe_data.get('title'), str),
                    rating=sanitize_value(recipe_data.get('rating'), float),
                    prep_time=sanitize_value(recipe_data.get('prep_time'), int),
                    cook_time=sanitize_value(recipe_data.get('cook_time'), int),
                    total_time=sanitize_value(recipe_data.get('total_time'), int),
                    description=sanitize_value(recipe_data.get('description'), str),
                    nutrients=process_nutrients(recipe_data.get('nutrients')),
                    serves=sanitize_value(recipe_data.get('serves'), str),
                )

                
                if not recipe.title or not recipe.cuisine:
                    logger.warning(
                        f"Record {idx}: Missing required fields (title: {recipe.title}, "
                        f"cuisine: {recipe.cuisine}), skipping"
                    )
                    failed += 1
                    continue

                db.add(recipe)
                successful += 1

                
                if idx % 100 == 0:
                    db.commit()
                    logger.info(f"Processed {idx} recipes...")

            except Exception as e:
                logger.error(f"Error processing record {idx}: {e}")
                failed += 1
                continue

        
        db.commit()
        logger.info(
            f"Data loading complete! "
            f"Successfully loaded: {successful}, Failed: {failed}"
        )

    except Exception as e:
        logger.error(f"Database error: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    
    import os

    json_path = os.path.join(
        os.path.dirname(__file__),
        "US_recipes_null.json"
    )
    load_recipes_from_json(json_path)
