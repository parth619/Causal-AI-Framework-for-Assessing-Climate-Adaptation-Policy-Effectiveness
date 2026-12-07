"""
CAFE-MH Database Engine & Session Management
Supports PostgreSQL with transparent SQLite fallback for development and test workflows.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from backend.app.core.config import settings

# Handle sqlite check_same_thread constraint
connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """FastAPI Dependency for database session injection."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def check_db_connection() -> dict:
    """Verifies live database connectivity and returns engine metadata."""
    from sqlalchemy import text
    is_pg = "postgresql" in settings.DATABASE_URL
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            return {
                "status": "ok",
                "database": "postgresql" if is_pg else "sqlite",
                "database_connected": True,
                "database_target": settings.DATABASE_URL.split("@")[-1] if "@" in settings.DATABASE_URL else settings.DATABASE_URL
            }
    except Exception as e:
        return {
            "status": "error",
            "database": "postgresql" if is_pg else "sqlite",
            "database_connected": False,
            "error": str(e)
        }
