# TaskFlow Backend

Production-ready FastAPI backend for collaborative task management with kanban boards, team workflows, notifications, and analytics.

## Features
- FastAPI + async SQLAlchemy with PostgreSQL
- JWT authentication with role-based access control
- Kanban boards with columns, tasks, comments, and real-time notifications via WebSockets
- Redis caching scaffold and notification broadcasting
- Analytics endpoints for project insights
- Comprehensive OpenAPI docs (`/docs`)
- Alembic migrations and Dockerized deployment
- Pytest suite with async fixtures

## Project Layout
```
app/
  api/                # Routers and dependencies
  core/               # Config, security, logging
  db/                 # Base, session, ORM models
  schemas/            # Pydantic models
  services/           # Business logic
  utils/              # Cache + notification helpers
alembic/              # Migration environment
tests/                # Unit and integration tests
```

## Getting Started
1. **Install dependencies**
   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Set environment variables**
   ```bash
   cp .env.example .env
   # update secrets, database, and redis URLs
   ```

3. **Run migrations**
   ```bash
   alembic upgrade head
   ```

4. **Start the API**
   ```bash
   uvicorn app.main:app --reload
   ```

### Docker
```bash
docker-compose up --build
```
This launches FastAPI (`http://localhost:8000`), PostgreSQL, and Redis containers and automatically applies migrations.

## Testing
Run the async test suite (uses SQLite):
```bash
pytest
```

## Migrations
- Create: `alembic revision --autogenerate -m "message"`
- Apply: `alembic upgrade head`
- Downgrade: `alembic downgrade -1`

## API Highlights
- `POST /api/v1/auth/register` & `POST /api/v1/auth/login`
- `GET /api/v1/users/me`, `PATCH /api/v1/users/me`
- `POST /api/v1/boards`, `GET /api/v1/boards/teams/{team_id}`
- `POST /api/v1/tasks`, `PATCH /api/v1/tasks/{task_id}`
- `GET /api/v1/notifications` and WebSocket stream at `/api/v1/notifications/ws?token=...`
- `GET /api/v1/analytics/boards/{board_id}`

Authentication uses `Authorization: Bearer <token>` headers.
