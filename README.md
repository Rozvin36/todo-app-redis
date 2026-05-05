# Todo App with Redis

A REST API for managing tasks built with FastAPI, SQLAlchemy, and Redis.

## Features

- CRUD operations for tasks (create, read, update, delete)
- Redis caching for GET endpoints (60 seconds for all tasks, 120 seconds for a single task)
- Cache invalidation on POST, PUT, and DELETE requests
- Rate limiting with Redis Sorted Sets (3 requests per 60 seconds per IP)
- Temporary share links for tasks (expire after 1 hour)
- Graceful degradation — the app works without Redis if it is unavailable

## Tech Stack

- FastAPI
- SQLAlchemy (async)
- Redis
- PostgreSQL
- Docker + Docker Compose
- Pydantic V2

## Project Structure

```
app/
├── routes/
│   ├── api.py          # CRUD endpoints
│   ├── limiting.py      # Rate limiting endpoint
│   └── timebox.py       # Share link endpoints
├── cpud.py              # Business logic (database + cache)
├── models.py            # SQLAlchemy models
├── schemas.py           # Pydantic schemas
├── database.py          # Database connection
├── dependencies.py      # FastAPI dependencies
├── config.py            # Environment configuration
├── enum.py              # Task status enum
└── main.py              # Application entry point
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /tasks | Get all tasks (cached) |
| GET | /tasks/{task_id} | Get task by ID (cached) |
| POST | /tasks | Create a new task |
| PUT | /tasks/{task_id} | Update a task |
| DELETE | /tasks/{task_id} | Delete a task |
| GET | /tasks/rate-limited | Get tasks with rate limiting |
| POST | /tasks/{task_id}/share | Create a share link |
| GET | /tasks/shared/{token} | Get task by share link |

## How to Run

### With Docker

```bash
docker-compose up --build
```

The app runs on `http://localhost:8000`.

### Without Docker

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Requires PostgreSQL and Redis running locally.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| POSTGRES_USER | — | Database user |
| POSTGRES_PASSWORD | — | Database password |
| POSTGRES_HOST | 127.0.0.1 | Database host |
| POSTGRES_PORT | 5432 | Database port |
| POSTGRES_DB | postgres | Database name |
| REDIS_HOST | localhost | Redis host |
| REDIS_PORT | 6379 | Redis port |

## API Documentation

After starting the app, open:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`