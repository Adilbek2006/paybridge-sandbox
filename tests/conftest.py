# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""All tests use a real PostgreSQL: row locks and commits cannot be mocked.

TEST_DATABASE_URL is used when it is set. Otherwise a local PostgreSQL is started by
pixeltable-pgserver, so neither Docker nor an installed database is needed.
"""
import os
import uuid

import psycopg
import pytest
from fastapi.testclient import TestClient

from paybridge import db as database
from paybridge.main import app
from paybridge.services.merchants import create_merchant

API_KEY, OTHER_KEY = "pb_test_demo_key_123", "pb_test_other_key_456"
MOCK_SECRET, ADMIN_TOKEN = "whsec_mock_test", "admin_test_token"


@pytest.fixture(scope="session")
def base_dsn(tmp_path_factory):
    if url := os.getenv("TEST_DATABASE_URL"):
        yield url
        return
    pytest.importorskip("pixeltable_pgserver", reason='run: pip install -e ".[dev]"')
    from paybridge.localpg import start
    server, url = start(tmp_path_factory.mktemp("pg"))
    yield url
    server.cleanup()


@pytest.fixture
def dsn(base_dsn, monkeypatch):
    """A separate schema per test, removed afterwards."""
    name = "test_" + uuid.uuid4().hex[:12]
    with psycopg.connect(base_dsn, autocommit=True) as admin:
        admin.execute(f"CREATE SCHEMA {name}")
        url = psycopg.conninfo.make_conninfo(base_dsn, options=f"-c search_path={name}")
        monkeypatch.setenv("DATABASE_URL", url)
        monkeypatch.setenv("MOCK_WEBHOOK_SECRET", MOCK_SECRET)
        monkeypatch.setenv("PAYBRIDGE_ADMIN_TOKEN", ADMIN_TOKEN)
        yield url
        admin.execute(f"DROP SCHEMA {name} CASCADE")


@pytest.fixture
def db(dsn):
    with database.connect(dsn) as conn:
        database.create_schema(conn)
        yield conn


@pytest.fixture
def merchant(db):
    return create_merchant(db, "Test shop", "http://shop.test/hook", API_KEY)


@pytest.fixture
def client(db, merchant):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth():
    return {"Authorization": f"Bearer {API_KEY}"}


def idem():
    return {"Idempotency-Key": str(uuid.uuid4())}


def payment_body(**overrides):
    body = {"amount": 150000, "currency": "KZT", "provider": "mock", "mock_scenario": "success",
            "return_url": "https://shop.example/return", "metadata": {"order_id": "1042"}}
    body.update(overrides)
    return body
