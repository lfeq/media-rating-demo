# Rating App API

FastAPI backend that lets users register, authenticate, and review media items with 1–5 star ratings. The service stores data with SQLModel on top of SQLite, keeps media-level aggregates, and exposes an authenticated REST API with automatically generated OpenAPI/Swagger docs.

## Features
- JWT-based authentication and password hashing (`argon2`)
- CRUD operations for users, media content, and ratings
- Automatic `average_rating` tracking for each media item
- SQLModel models managed through Alembic migrations
- Async SQLAlchemy/SQLite stack (works with Postgres by updating the database URL)

## Prerequisites
- Python 3.11+ (3.10 works, but the project targets 3.11)
- SQLite (bundled with Python)

## Installation
1. Clone the repository
   ```bash
   git clone https://github.com/lfeq/media-rating-demo
   cd media-rating-demo
   ```
2. Create and activate a virtual environment
   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Windows: .venv\Scripts\activate
   ```
3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```


## Environment Variables
Create a `.env` file at the project root with the required secrets:
```env
SECRET_KEY=replace-with-random-hex
FERNET_KEY=replace-with-fernet-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```
- Generate a random secret: `openssl rand -hex 32`
- Generate a Fernet key:
  ```bash
  python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
  ```

## Database & Migrations
The default configuration uses SQLite (`test.db` in the project root). Update `SQLALCHEMY_DATABASE_URL` in `app/db/database.py` and `sqlalchemy.url` in `alembic.ini` if you switch to another engine.

Common Alembic commands (run from the repository root with the virtualenv active):
```bash
# Generate a new migration after model changes
alembic revision --autogenerate -m "describe the change"

# Apply the latest migrations
alembic upgrade head

# Roll back the last migration
alembic downgrade -1
```

## Running the API
Start the development server with Uvicorn:
```bash
uvicorn main:app --reload
```
The API is then available at `http://127.0.0.1:8000`. Explore interactive docs at:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Project Structure
```
app/
  api/                      # Versioned API routers
  core/                     # Security & configuration helpers
  db/                       # Models and database utilities
  schemas/                  # Pydantic request/response models
  services/                 # Business logic and operations
alembic/                    # Migration environment and revisions
main.py                     # FastAPI application entry point
README.md                   # Project documentation
```


