# backend/main.py
# ─────────────────────────────────────────────
# FastAPI application entry point
# Run: uvicorn backend.main:app --reload
# ─────────────────────────────────────────────
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from backend.utils.config import get_settings
from backend.database.db import engine, Base
from backend.routes import auth, users, ai

from backend.utils.ssl_fix import apply_ssl_fixes
apply_ssl_fixes()

# ── Import all models so SQLAlchemy sees them before create_all ───
from backend.models import user  # noqa: F401

settings = get_settings()

# ── Rate limiter (simple, no Redis needed for hackathon) ──────────
limiter = Limiter(key_func=get_remote_address)

# ── Create tables on startup ──────────────────────────────────────
Base.metadata.create_all(bind=engine)

# ── FastAPI app ───────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## 🚀 AI Hackathon Authentication Module

A complete, reusable authentication system with JWT, roles, and protected routes.

### Quick Start
1. `POST /auth/register` — create account
2. `POST /auth/login` — get tokens
3. Add `Authorization: Bearer <token>` header to protected routes
4. Extend `/ai` routes with your LLM integration

### Auth Flow
```
Register → Login → Get JWT → Use JWT in Authorization header
```
    """,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── Rate limiting ─────────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── CORS — allow Streamlit frontend ──────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Global validation error handler ──────────────────────────────
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Returns readable validation errors (not FastAPI's default verbose format)."""
    errors = []
    for error in exc.errors():
        field = " → ".join(str(loc) for loc in error["loc"] if loc != "body")
        errors.append({"field": field, "message": error["msg"]})
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": errors, "success": False},
    )

# ── Routes ────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(ai.router)


# ── Health check ──────────────────────────────────────────────────
@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@app.get("/", tags=["System"])
def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "docs": "/docs",
        "health": "/health",
    }
