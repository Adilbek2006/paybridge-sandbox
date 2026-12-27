# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""PostgreSQL connection and schema. Owner: Adilbek."""
import os
from collections.abc import Iterator
from importlib.resources import files

import psycopg

SCHEMA = files("paybridge").joinpath("notifications/schema.sql")


def connect(dsn: str | None = None) -> psycopg.Connection:
    # autocommit: every "with conn.transaction()" block is exactly one database transaction
    return psycopg.connect(dsn or os.environ["DATABASE_URL"], autocommit=True)


def create_schema(conn: psycopg.Connection) -> None:
    with conn.transaction():
        # two processes may start together; the lock lets only one create the tables
        conn.execute("SELECT pg_advisory_xact_lock(7242)")
        conn.execute(SCHEMA.read_text(encoding="utf-8"))


def get_conn() -> Iterator[psycopg.Connection]:
    """FastAPI dependency: one connection per request."""
    with connect() as conn:
        yield conn
