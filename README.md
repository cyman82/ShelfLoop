# ShelfLoop Backend

Production-ready FastAPI backend for a community book-sharing platform.

## Stack

- FastAPI
- PostgreSQL
- SQLAlchemy 2.0 async ORM
- Alembic
- JWT auth
- Pydantic V2

## Quick Start

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and update values.
4. Run migrations:

```bash
alembic upgrade head
```

5. Start the API:

```bash
uvicorn app.main:app --reload
```

The API is served at `http://127.0.0.1:8000`, with docs at `/docs`.
