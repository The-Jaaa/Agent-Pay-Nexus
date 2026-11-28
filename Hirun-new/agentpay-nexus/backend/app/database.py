import os

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker


def normalize_database_url(url: str) -> str:
    """Accept the plain postgres:// URLs that managed databases (e.g. Choreo/Aiven) hand out."""
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


# Local default is a file next to the code; container images override this with a /tmp path
# because Choreo containers have a read-only filesystem apart from /tmp.
DATABASE_URL = normalize_database_url(os.getenv("DATABASE_URL", "sqlite:///./agentpay.db"))
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True, pool_pre_ping=True)
if DATABASE_URL.startswith("sqlite"):
    # Enforce foreign keys like PostgreSQL does, so ordering bugs show up in local tests too.
    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection, _record):
        dbapi_connection.execute("PRAGMA foreign_keys=ON")

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
