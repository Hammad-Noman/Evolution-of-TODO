# Todo Backend - Phase II

FastAPI backend for the Full-Stack Todo Application.

## Tech Stack

- **Python**: 3.13+
- **Framework**: FastAPI 0.109+
- **ORM**: SQLModel 0.0.14+
- **Database**: Neon PostgreSQL (asyncpg driver)
- **Auth**: JWT with HTTP-Only cookies
- **Password Hashing**: Argon2id
- **Package Manager**: UV

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI app entry point
│   ├── db.py             # Database connection
│   ├── deps.py           # Dependency injection
│   ├── models/           # SQLModel entities
│   ├── schemas/          # Pydantic request/response schemas
│   ├── services/         # Business logic
│   ├── routers/          # API endpoints
│   └── utils/            # Utilities (security, etc.)
├── tests/
│   ├── unit/             # Unit tests
│   └── integration/      # Integration tests
├── config.py             # Configuration management
├── pyproject.toml        # Dependencies and tools
└── .env                  # Environment variables (create from .env.example)
```

## Setup Instructions

### 1. Install UV (if not already installed)

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Install Dependencies

```bash
cd backend
uv sync
```

This will:
- Create a virtual environment
- Install all dependencies from `pyproject.toml`
- Install dev dependencies (pytest, ruff, black)

### 3. Configure Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and set your values:
# - DATABASE_URL: Your Neon PostgreSQL connection string
# - SECRET_KEY: Generate with: python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**Required Environment Variables**:
```env
DATABASE_URL=postgresql+asyncpg://user:password@host/database?sslmode=require
SECRET_KEY=your-generated-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=60
FRONTEND_URL=http://localhost:3000
ENVIRONMENT=development
```

### 4. Run Development Server

```bash
# Using uvicorn directly
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using the script in main.py
uv run python -m app.main
```

The API will be available at:
- **API**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## Development

### Code Quality

```bash
# Format code with Black
uv run black app tests

# Lint with Ruff
uv run ruff check app tests

# Fix linting issues automatically
uv run ruff check --fix app tests
```

### Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=app --cov-report=term-missing

# Run specific test file
uv run pytest tests/integration/test_auth.py

# Run with verbose output
uv run pytest -v
```

## API Documentation

### Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "environment": "development",
  "version": "1.0.0"
}
```

### Authentication Endpoints (Future)

- `POST /api/v1/auth/register` - Create user account
- `POST /api/v1/auth/login` - Authenticate and receive JWT cookie
- `POST /api/v1/auth/logout` - Clear auth cookie

### Task Endpoints (Future)

- `GET /api/v1/tasks` - List user's tasks
- `POST /api/v1/tasks` - Create new task
- `GET /api/v1/tasks/{id}` - Get task by ID
- `PATCH /api/v1/tasks/{id}` - Update task
- `DELETE /api/v1/tasks/{id}` - Delete task

## Architecture

### Layered Architecture (ADR-002)

```
Routers → Services → Models → Database
   ↓         ↓         ↓         ↓
(HTTP)  (Business)  (ORM)    (Neon)
```

### Key Decisions (ADR-003)

1. **UUID Primary Keys**: All entities use UUID for security
2. **HTTP-Only Cookies**: JWT tokens stored in cookies (XSS protection)
3. **REST Protocol**: Strict REST API for frontend communication

## Configuration

Settings are managed via `pydantic-settings` in `config.py`:

- Environment variables loaded from `.env` file
- Validation ensures required variables are present
- Type-safe access via `settings` object

## Dependencies

### Core
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `sqlmodel` - ORM (SQLAlchemy + Pydantic)
- `asyncpg` - Async PostgreSQL driver
- `pydantic-settings` - Configuration management
- `python-jose` - JWT handling
- `passlib[argon2]` - Password hashing
- `python-multipart` - Form data parsing

### Dev
- `pytest` - Testing framework
- `pytest-asyncio` - Async test support
- `httpx` - HTTP client for testing
- `pytest-cov` - Coverage reporting
- `ruff` - Fast Python linter
- `black` - Code formatter

## References

- **Specification**: `../specs/002-fullstack-web-app/spec.md`
- **Implementation Plan**: `../specs/002-fullstack-web-app/plan.md`
- **Tasks**: `../specs/002-fullstack-web-app/tasks.md`
- **ADR-003**: Phase II Full-Stack Architecture

## Next Steps

1. ✅ **T001-T009**: Backend setup complete
2. ⏳ **T010-T015**: Implement database connection and security utilities
3. ⏳ **T016-T022**: Build authentication system
4. ⏳ **T030-T041**: Implement task CRUD with data isolation

---

**Version**: 1.0.0 | **Phase**: II (150 points) | **Status**: Setup Complete
