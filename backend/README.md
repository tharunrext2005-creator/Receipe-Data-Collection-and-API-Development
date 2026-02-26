# Recipe API Backend

A production-ready FastAPI backend for recipe management and search with PostgreSQL and SQLAlchemy ORM.

## Features

✅ **RESTful API** with paginated recipe listing
✅ **Advanced Search** with multiple filter options
✅ **PostgreSQL Database** with optimized indexing
✅ **SQLAlchemy ORM** for type-safe database operations
✅ **Pydantic Schemas** for request/response validation
✅ **CORS Middleware** for cross-origin requests
✅ **Data Loader** with NaN/null value handling
✅ **Production-Ready** code structure and error handling

## Project Structure

```
backend/
├── main.py              # FastAPI application with endpoints
├── models.py            # SQLAlchemy Recipe model
├── database.py          # Database engine and session configuration
├── schemas.py           # Pydantic request/response schemas
├── load_data.py         # JSON data loader with null handling
├── US_recipes_null.json # Recipe dataset
├── requirements.txt     # Python dependencies
├── .env.example         # Environment configuration template
└── README.md            # This file
```

## Installation

### Prerequisites
- Python 3.9+
- PostgreSQL 12+
- pip

### Setup

1. **Clone/Create Project**
```bash
cd backend
```

2. **Create Virtual Environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure Database**
```bash
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

5. **Load Sample Data**
```bash
python load_data.py
```

6. **Start the Server**
```bash
python main.py
# Or with uvicorn directly:
# uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Endpoints

### 1. Health Check
```
GET /health
```
Returns API health status.

### 2. Get Recipes (Paginated)
```
GET /api/recipes?page=1&limit=10
```

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 10, max: 100)

**Response:**
```json
{
  "page": 1,
  "limit": 10,
  "total": 150,
  "data": [
    {
      "id": 1,
      "cuisine": "Italian",
      "title": "Pasta Carbonara",
      "rating": 4.8,
      "prep_time": 10,
      "cook_time": 20,
      "total_time": 30,
      "description": "Classic Roman pasta dish",
      "nutrients": {"calories": 450, "protein": 15},
      "serves": "2"
    }
  ]
}
```

### 3. Search Recipes
```
GET /api/recipes/search?title=pasta&cuisine=Italian&rating_min=4.0&limit=10
```

**Query Parameters:**
- `title`: Partial match on recipe title (case-insensitive)
- `cuisine`: Exact cuisine match
- `rating_min`: Minimum rating (0-5)
- `rating_max`: Maximum rating (0-5)
- `rating_eq`: Exact rating match
- `total_time_min`: Minimum total time (minutes)
- `total_time_max`: Maximum total time (minutes)
- `total_time_eq`: Exact total time (minutes)
- `calories_min`: Minimum calories
- `calories_max`: Maximum calories
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 10)

**Response:** Same format as Get Recipes endpoint

### 4. Get Single Recipe
```
GET /api/recipes/{recipe_id}
```

**Response:**
```json
{
  "id": 1,
  "cuisine": "Italian",
  "title": "Pasta Carbonara",
  "rating": 4.8,
  "prep_time": 10,
  "cook_time": 20,
  "total_time": 30,
  "description": "Classic Roman pasta dish",
  "nutrients": {"calories": 450, "protein": 15},
  "serves": "2"
}
```

## Database Schema

### Recipe Table
```sql
CREATE TABLE recipes (
  id SERIAL PRIMARY KEY,
  cuisine VARCHAR(100) NOT NULL,
  title VARCHAR(500) NOT NULL,
  rating FLOAT,
  prep_time INTEGER,
  cook_time INTEGER,
  total_time INTEGER,
  description TEXT,
  nutrients JSONB,
  serves VARCHAR(50)
);

-- Indexes for performance
CREATE INDEX idx_title ON recipes(title);
CREATE INDEX idx_title_cuisine ON recipes(title, cuisine);
CREATE INDEX idx_rating ON recipes(rating);
```

## Data Loading

The `load_data.py` script:
- ✅ Reads JSON dataset
- ✅ Validates required fields (title, cuisine)
- ✅ Handles NaN values (converts to NULL)
- ✅ Sanitizes numeric values
- ✅ Processes nested JSON (nutrients)
- ✅ Batch commits for performance
- ✅ Detailed logging

### Usage
```bash
python load_data.py
```

## Configuration

Edit `.env` file to customize:

```env
# Database URL
DATABASE_URL=postgresql://user:password@localhost:5432/recipes_db

# Debug mode
DEBUG=True

# CORS origins (production)
ALLOWED_ORIGINS=https://example.com
```

## Performance Considerations

1. **Indexing**: Created indexes on frequently queried columns
2. **Pagination**: Prevents memory overload with large datasets
3. **Batch Loading**: Data loaded in batches for efficiency
4. **Connection Pooling**: SQLAlchemy connection pool configured
5. **Query Optimization**: Dynamic query building for complex searches

## Error Handling

All endpoints include:
- ✅ Input validation with Pydantic
- ✅ HTTP error responses (400, 404, 500)
- ✅ Detailed error logging
- ✅ Graceful null value handling

## Development

### Run with auto-reload
```bash
uvicorn main:app --reload --port 8000
```

### Database Migration (if needed)
```bash
# Drop and recreate tables (development only)
python -c "from database import Base, engine; Base.metadata.drop_all(engine); Base.metadata.create_all(engine)"
```

### Run Tests
```bash
pytest tests/
```

## Production Deployment

1. **Configure environment** - Update .env with production credentials
2. **Use production ASGI server** - Gunicorn + Uvicorn
3. **Enable CORS properly** - Specify allowed origins
4. **Set DEBUG=False** - Disable debug mode
5. **Add authentication** - JWT tokens or OAuth2
6. **Setup monitoring** - Access logs, error tracking
7. **Database backups** - Regular PostgreSQL backups

### Gunicorn Example
```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## License

MIT

## Support

For issues or questions, please create an issue in the repository.
