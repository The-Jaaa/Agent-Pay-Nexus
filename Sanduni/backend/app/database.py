"""Configure the database engine, schema initialization, and session lifecycles."""

import logging
import os

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .constants import DEFAULT_DAILY_LIMIT, MONEY_DECIMAL_PLACES, MONEY_MAX_DIGITS

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./agentpay.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """Declarative base shared by all AgentPay persistence models."""


def get_db():
    """Yield a request-scoped read session and close it when the request ends."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def initialize_database():
    """Create missing tables and add the supported columns to older databases."""
    Base.metadata.create_all(engine)
    with engine.begin() as connection:
        guard = "IF NOT EXISTS " if connection.dialect.name == "postgresql" else ""
        if "daily_limit" not in {col["name"] for col in inspect(connection).get_columns("accounts")}:
            connection.execute(
                text(
                    f"ALTER TABLE accounts ADD COLUMN {guard}daily_limit "
                    f"NUMERIC({MONEY_MAX_DIGITS},{MONEY_DECIMAL_PLACES}) "
                    f"NOT NULL DEFAULT {DEFAULT_DAILY_LIMIT}"
                )
            )
        product_columns = {col["name"] for col in inspect(connection).get_columns("products")}
        for column, definition in (("category", "VARCHAR(60)"), ("image_url", "VARCHAR(200)")):
            if column not in product_columns:
                connection.execute(text(f"ALTER TABLE products ADD COLUMN {guard}{column} {definition}"))


def write_db():
    """Yield a write session, commit on success, or roll back unsuccessful writes.

    Integrity conflicts become HTTP 409; other database errors propagate to the caller.
    """
    with SessionLocal() as db:
        # SQLite ignores FOR UPDATE. Reserve its write lock before reading workflow state.
        if db.bind.dialect.name == "sqlite":
            db.execute(text("BEGIN IMMEDIATE"))
        try:
            yield db
            db.commit()
        except IntegrityError as exc:
            from .transport import fail

            db.rollback()
            logger.warning("Database write rolled back after %s", type(exc).__name__)
            fail(409, "concurrent_conflict", "A concurrent update conflicted with this request")
        except SQLAlchemyError as exc:
            db.rollback()
            logger.warning("Database write rolled back after %s", type(exc).__name__)
            raise
