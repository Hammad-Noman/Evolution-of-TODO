"""FastAPI application entry point.

Phase II Todo Application - RESTful API Backend.
Reference: spec.md v1.1.0, plan.md v1.0.0, ADR-003.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded

from config import settings
from app.middleware.rate_limiter import get_limiter, rate_limit_exceeded_handler


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager.

    Handles startup and shutdown events.
    Creates database tables on startup.
    Task: T013 (Phase 2: Foundational Infrastructure)
    """
    # Startup
    print("FastAPI application starting...")
    print(f"Environment: {settings.ENVIRONMENT}")
    print(f"CORS Origin: {settings.FRONTEND_URL}")

    # Create database tables
    from app.database import create_tables

    print("Creating database tables...")
    await create_tables()
    print("Database tables created successfully")

    yield

    # Shutdown
    print("FastAPI application shutting down...")


# Initialize FastAPI application
app = FastAPI(
    title="Todo API",
    description="Phase II Full-Stack Todo Application - Backend API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Initialize rate limiter
limiter = get_limiter()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

# Configure CORS for frontend communication
# Reference: ADR-003 (HTTP-Only cookies require credentials=True)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,  # Required for HTTP-Only cookies
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
# Task: T022 (Phase 3: Scenario A - Authentication)
# Task: T036 (Phase 4: Scenario B & C - Task CRUD)
from app.routers import auth, chat, task

app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
app.include_router(task.router, prefix="/api/v1/tasks", tags=["tasks"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """Health check endpoint.

    Returns:
        dict: Application health status.
    """
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "version": "1.0.0",
    }


@app.get("/", tags=["root"])
async def root() -> dict[str, str]:
    """Root endpoint with API information.

    Returns:
        dict: Welcome message and documentation links.
    """
    return {
        "message": "Todo API - Phase II Full-Stack Application",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
