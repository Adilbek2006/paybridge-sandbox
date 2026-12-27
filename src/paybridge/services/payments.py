# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Payment service on PostgreSQL (FR-03, FR-04, FR-06, FR-07, FR-14). Owner: Adilbek."""
import secrets
import string

import psycopg
from psycopg.rows import class_row
from psycopg.types.json import Jsonb

from ..domain.models import CreatePaymentRequest, Payment, StatusChange
from ..domain.state_machine import PaymentStatus, ensure_transition
from ..providers.registry import get_provider
from .transitions import change_status

_ALPHABET = string.digits + string.ascii_uppercase
S = PaymentStatus


def new_id(prefix: str) -> str:
    return prefix + "_" + "".join(secrets.choice(_ALPHABET) for _ in range(26))


class PaymentNotFound(Exception):
    pass


class RefundTooLarge(Exception):
    pass


def _select(conn: psycopg.Connection, where: str, params: tuple) -> list[Payment]:
    with conn.cursor(row_factory=class_row(Payment)) as cur:
        return cur.execute(f"SELECT * FROM payments WHERE {where}", params).fetchall()


def _own(conn: psycopg.Connection, merchant_id: str, payment_id: str, lock: bool = False) -> Payment:
    # another merchant's payment looks exactly like a missing one (FR-02)
    rows = _select(conn, "id = %s AND merchant_id = %s" + (" FOR UPDATE" if lock else ""), (payment_id, merchant_id))
    if not rows:
        raise PaymentNotFound(payment_id)
    return rows[0]


def create(conn: psycopg.Connection, merchant_id: str, req: CreatePaymentRequest) -> Payment:
    provider = get_provider(req.provider)
    if provider is None:
        raise ValueError(f"Provider '{req.provider}' is not available in this build")
    payment_id = new_id("pay")
    result = provider.create_payment(payment_id, req)
    with conn.transaction():
        conn.execute(
            "INSERT INTO payments (id, merchant_id, status, amount, currency, provider, provider_payment_id, "
            "checkout_url, description, metadata) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (payment_id, merchant_id, S.REQUIRES_ACTION.value, req.amount, req.currency, req.provider,
             result.provider_payment_id, result.checkout_url, req.description, Jsonb(req.metadata)))
        conn.execute("INSERT INTO status_history (payment_id, to_status, source) VALUES (%s, %s, 'api')",
                     (payment_id, S.REQUIRES_ACTION.value))
        current = S.REQUIRES_ACTION
        if result.status in (S.PROCESSING, S.SUCCEEDED):
            change_status(conn, payment_id, current, S.PROCESSING, "provider")
            current = S.PROCESSING
        if result.status in (S.SUCCEEDED, S.FAILED):
            change_status(conn, payment_id, current, result.status, "provider")
    return _own(conn, merchant_id, payment_id)


def get(conn: psycopg.Connection, merchant_id: str, payment_id: str) -> Payment:
    payment = _own(conn, merchant_id, payment_id)
    rows = conn.execute("SELECT from_status, to_status, source, created_at FROM status_history "
                        "WHERE payment_id = %s ORDER BY id", (payment_id,))
    payment.status_history = [StatusChange(from_status=a, to_status=b, source=c, at=d) for a, b, c, d in rows]
    return payment


def list_payments(conn: psycopg.Connection, merchant_id: str) -> list[Payment]:
    return _select(conn, "merchant_id = %s ORDER BY created_at DESC, id LIMIT 100", (merchant_id,))


def cancel(conn: psycopg.Connection, merchant_id: str, payment_id: str) -> Payment:
    with conn.transaction():
        payment = _own(conn, merchant_id, payment_id, lock=True)
        change_status(conn, payment_id, payment.status, S.CANCELED, "api")
    return _own(conn, merchant_id, payment_id)


def refund(conn: psycopg.Connection, merchant_id: str, payment_id: str, amount: int | None) -> Payment:
    with conn.transaction():
        payment = _own(conn, merchant_id, payment_id, lock=True)
        remaining = payment.amount - payment.amount_refunded
        amount = amount or remaining
        target = S.REFUNDED if amount == remaining else S.PARTIALLY_REFUNDED
        ensure_transition(payment.status, target)
        if amount > remaining:
            raise RefundTooLarge(f"Requested {amount}, refundable {remaining}")
        get_provider(payment.provider).refund(payment.provider_payment_id, amount)
        conn.execute("UPDATE payments SET amount_refunded = amount_refunded + %s WHERE id = %s", (amount, payment_id))
        change_status(conn, payment_id, payment.status, target, "api")
    return _own(conn, merchant_id, payment_id)


def notifications(conn: psycopg.Connection, merchant_id: str, payment_id: str) -> list[dict]:
    """Delivery log of one payment (FR-13, FR-16)."""
    _own(conn, merchant_id, payment_id)
    result = []
    for event_id, kind, status, attempts, next_at in conn.execute(
            "SELECT id, type, status, attempts, next_attempt_at FROM outbox_events "
            "WHERE payment_id = %s ORDER BY created_at", (payment_id,)).fetchall():
        tries = conn.execute("SELECT http_status, latency_ms, error, created_at FROM delivery_attempts "
                             "WHERE outbox_event_id = %s ORDER BY id", (event_id,)).fetchall()
        result.append({"id": event_id, "type": kind, "status": status, "attempts": attempts,
                       "next_attempt_at": next_at.isoformat() if status == "pending" else None,
                       "log": [{"http_status": a, "latency_ms": b, "error": c, "at": d.isoformat()}
                               for a, b, c, d in tries]})
    return result
