# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Idempotency on PostgreSQL (FR-08, NFR-02). Owner: Adilbek.

The key and the payment are written in ONE transaction. A second request with the same key
waits on the primary key until the first one commits, then returns the stored answer. If the
process crashes, both are rolled back and the client can safely retry.
"""
import hashlib
import json
from collections.abc import Callable

import psycopg
from psycopg.types.json import Jsonb


class IdempotencyConflict(Exception):
    """Same key reused with a different request body."""


def hash_request(body: dict) -> str:
    return hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()


def run_once(conn: psycopg.Connection, merchant_id: str, endpoint: str, key: str, body: dict,
             action: Callable[[], tuple[int, dict]]) -> tuple[int, dict]:
    request_hash, where = hash_request(body), (merchant_id, endpoint, key)
    with conn.transaction():
        is_new = conn.execute(
            "INSERT INTO idempotency_keys (merchant_id, endpoint, key, request_hash) VALUES (%s, %s, %s, %s) "
            "ON CONFLICT DO NOTHING", (*where, request_hash)).rowcount == 1
        if not is_new:
            stored_hash, code, response = conn.execute(
                "SELECT request_hash, response_code, response_body FROM idempotency_keys "
                "WHERE merchant_id = %s AND endpoint = %s AND key = %s", where).fetchone()
            if stored_hash != request_hash:
                raise IdempotencyConflict()
            return code, response
        code, response = action()
        conn.execute("UPDATE idempotency_keys SET response_code = %s, response_body = %s "
                     "WHERE merchant_id = %s AND endpoint = %s AND key = %s", (code, Jsonb(response), *where))
        return code, response
