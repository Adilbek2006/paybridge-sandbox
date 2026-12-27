# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Outbox delivery worker (FR-12, FR-13, NFR-04; ADR-003, ADR-004). Owner: Nurbol.

Run: python -m paybridge.notifications.worker
"""
import os
import time
import urllib.error
import urllib.request
from collections.abc import Callable

import psycopg

from .signing import sign

# Waiting time after failed attempt 1..7. Attempt 8 is the last one (FR-13).
BACKOFF_SECONDS = (30, 120, 600, 1800, 7200, 21600, 43200)
MAX_ATTEMPTS = len(BACKOFF_SECONDS) + 1
HTTP_TIMEOUT_SECONDS = 10

# (url, body, signature) -> (http status or None, error text or None)
Sender = Callable[[str, bytes, str], tuple[int | None, str | None]]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # a 3xx answer is a failed delivery, not a new target


_opener = urllib.request.build_opener(_NoRedirect)


def http_send(url: str, body: bytes, signature: str) -> tuple[int | None, str | None]:
    request = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/json", "PayBridge-Signature": signature})
    try:
        with _opener.open(request, timeout=HTTP_TIMEOUT_SECONDS) as response:
            return response.status, None
    except urllib.error.HTTPError as exc:
        return exc.code, f"HTTP {exc.code}"
    except (OSError, ValueError) as exc:  # refused, timeout, broken connection, bad URL
        return None, type(exc).__name__


def deliver_next(conn: psycopg.Connection, send: Sender = http_send,
                 backoff_scale: float = 1.0) -> bool:
    """Deliver one due event. Returns False when nothing is due.

    The row stays locked until the result is stored. If the worker dies, PostgreSQL
    drops the lock and the event is still 'pending', so another worker delivers it.
    """
    with conn.transaction():
        row = conn.execute(
            "SELECT o.id, o.payload, o.attempts, m.webhook_url, m.webhook_secret "
            "FROM outbox_events o JOIN payments p ON p.id = o.payment_id JOIN merchants m ON m.id = p.merchant_id "
            "WHERE o.status = 'pending' AND o.next_attempt_at <= now() AND m.webhook_url IS NOT NULL "
            "ORDER BY o.next_attempt_at LIMIT 1 FOR UPDATE OF o SKIP LOCKED").fetchone()
        if row is None:
            return False
        event_id, payload, attempts, url, secret = row

        body = payload.encode()
        started = time.monotonic()
        status_code, error = send(url, body, sign(secret, body))
        latency_ms = int((time.monotonic() - started) * 1000)

        attempts += 1
        conn.execute("INSERT INTO delivery_attempts (outbox_event_id, http_status, latency_ms, error) "
                     "VALUES (%s, %s, %s, %s)", (event_id, status_code, latency_ms, error))
        if status_code is not None and 200 <= status_code < 300:
            conn.execute("UPDATE outbox_events SET status = 'delivered', attempts = %s WHERE id = %s",
                         (attempts, event_id))
        elif attempts >= MAX_ATTEMPTS:
            conn.execute("UPDATE outbox_events SET status = 'failed', attempts = %s WHERE id = %s",
                         (attempts, event_id))
        else:
            delay = BACKOFF_SECONDS[attempts - 1] * backoff_scale
            # clock_timestamp(): now() is frozen at the start of the transaction
            conn.execute("UPDATE outbox_events SET attempts = %s, "
                         "next_attempt_at = clock_timestamp() + make_interval(secs => %s) WHERE id = %s",
                         (attempts, delay, event_id))
    return True


def main() -> None:
    dsn = os.environ["DATABASE_URL"]
    scale = float(os.getenv("PAYBRIDGE_BACKOFF_SCALE", "1"))  # < 1 only in tests and demos
    with psycopg.connect(dsn, autocommit=True) as conn:
        while True:
            if not deliver_next(conn, backoff_scale=scale):
                time.sleep(0.05 if scale < 1 else 1)


if __name__ == "__main__":
    main()
