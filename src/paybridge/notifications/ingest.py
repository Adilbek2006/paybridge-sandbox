# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Apply a verified provider event (FR-10, FR-11, FR-12; ADR-003). Owner: Nurbol.

Everything happens in ONE database transaction: remember the event id, change the
payment status, write the history row and queue the merchant notification. A crash at
any point leaves either all four changes or none of them.
"""
import json
import secrets
from datetime import datetime, timezone

import psycopg

from ..domain.state_machine import InvalidTransition, PaymentStatus, ensure_transition


class UnknownPayment(Exception):
    pass


def apply_provider_event(conn: psycopg.Connection, provider: str, event_id: str,
                         payment_id: str, target: PaymentStatus) -> str:
    """Returns 'applied', 'duplicate' or 'illegal_transition'."""
    with conn.transaction():
        # The row lock serialises concurrent events of the same payment.
        row = conn.execute("SELECT status, amount, currency FROM payments WHERE id = %s FOR UPDATE",
                           (payment_id,)).fetchone()
        if row is None:
            raise UnknownPayment(payment_id)
        current, amount, currency = PaymentStatus(row[0]), row[1], row[2]

        try:
            ensure_transition(current, target)
            outcome = "applied"
        except InvalidTransition:
            outcome = "illegal_transition"

        inserted = conn.execute(
            "INSERT INTO provider_events (provider, event_id, payment_id, outcome) VALUES (%s, %s, %s, %s) "
            "ON CONFLICT DO NOTHING", (provider, event_id, payment_id, outcome)).rowcount
        if inserted == 0:
            return "duplicate"
        if outcome != "applied":
            return outcome

        conn.execute("UPDATE payments SET status = %s WHERE id = %s", (target.value, payment_id))
        conn.execute("INSERT INTO status_history (payment_id, from_status, to_status, source) "
                     "VALUES (%s, %s, %s, 'provider_webhook')", (payment_id, current.value, target.value))
        outbox_id = "evt_" + secrets.token_hex(13)
        payload = json.dumps({
            "id": outbox_id, "type": f"payment.{target.value}",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "data": {"payment": {"id": payment_id, "status": target.value,
                                 "amount": amount, "currency": currency}},
        })
        conn.execute("INSERT INTO outbox_events (id, payment_id, type, payload) VALUES (%s, %s, %s, %s)",
                     (outbox_id, payment_id, f"payment.{target.value}", payload))
        return "applied"
