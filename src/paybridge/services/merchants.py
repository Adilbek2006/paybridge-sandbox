# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Merchants and API keys (FR-01, FR-02). Owner: Adilbek."""
import hashlib
import secrets

import psycopg

from .payments import new_id


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def create_merchant(conn: psycopg.Connection, name: str, webhook_url: str | None, api_key: str | None = None) -> dict:
    """The API key and the signing secret are returned only here."""
    merchant_id, api_key = new_id("merch"), api_key or "pb_test_" + secrets.token_urlsafe(24)
    secret = "whsec_pb_" + secrets.token_hex(24)
    conn.execute("INSERT INTO merchants (id, name, key_hash, webhook_url, webhook_secret) VALUES (%s, %s, %s, %s, %s)",
                 (merchant_id, name, hash_key(api_key), webhook_url, secret))
    return {"id": merchant_id, "name": name, "api_key": api_key, "webhook_url": webhook_url, "signing_secret": secret}


def find_by_key(conn: psycopg.Connection, api_key: str) -> str | None:
    row = conn.execute("SELECT id FROM merchants WHERE key_hash = %s", (hash_key(api_key),)).fetchone()
    return row[0] if row else None
