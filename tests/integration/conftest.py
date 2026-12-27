# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""These tests need a real PostgreSQL: row locks and commits cannot be mocked."""
import os
import uuid
from pathlib import Path

import psycopg
import pytest

SCHEMA = Path(__file__).resolve().parents[2] / "src/paybridge/notifications/schema.sql"


@pytest.fixture
def dsn():
    """A separate schema per test, removed afterwards."""
    base = os.getenv("TEST_DATABASE_URL")
    if not base:
        pytest.skip("TEST_DATABASE_URL is not set (docker compose up -d db)")
    name = "test_" + uuid.uuid4().hex[:12]
    with psycopg.connect(base, autocommit=True) as admin:
        admin.execute(f"CREATE SCHEMA {name}")
        yield psycopg.conninfo.make_conninfo(base, options=f"-c search_path={name}")
        admin.execute(f"DROP SCHEMA {name} CASCADE")


@pytest.fixture
def db(dsn):
    with psycopg.connect(dsn, autocommit=True) as conn:
        conn.execute(SCHEMA.read_text(encoding="utf-8"))
        conn.execute("INSERT INTO payments VALUES ('pay_1', 'processing', 1000, 'KZT', 'http://shop.test/hook')")
        yield conn
