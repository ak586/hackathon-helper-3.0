# backend/database/db.py
# ─────────────────────────────────────────────
# SQLAlchemy engine + session factory
# SQLite by default — swap DATABASE_URL for Postgres with zero code changes
# ─────────────────────────────────────────────
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from backend.utils.config import get_settings

settings = get_settings()

# connect_args only needed for SQLite (allows multi-thread access)
connect_args = {"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=settings.DEBUG,      # logs SQL in dev; set DEBUG=False in prod
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """All ORM models inherit from this."""
    pass


# ── Dependency injected into every FastAPI route that needs DB ──
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
