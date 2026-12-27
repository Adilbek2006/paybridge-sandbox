# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""The only place where a payment status changes (FR-11, FR-12, FR-15). Owner: Adilbek."""
import json
import secrets
from datetime import datetime, timezone

import psycopg

from ..domain.state_machine import PaymentStatus, ensure_transition


def change_status(conn: psycopg.Connection, payment_id: str, current: PaymentStatus,
                  target: PaymentStatus, source: str) -> None:
    """Status, history and merchant notification. Call inside a transaction with the payment row locked."""
    ensure_transition(current, target)
    amount, currency, refunded, metadata = conn.execute(
        "UPDATE payments SET status = %s, updated_at = now() WHERE id = %s "
        "RETURNING amount, currency, amount_refunded, metadata", (target.value, payment_id)).fetchone()
    conn.execute("INSERT INTO status_history (payment_id, from_status, to_status, source) VALUES (%s, %s, %s, %s)",
                 (payment_id, current.value, target.value, source))
    event_id, event_type = "evt_" + secrets.token_hex(13), f"payment.{target.value}"
    payload = json.dumps({
        "id": event_id, "type": event_type, "created_at": datetime.now(timezone.utc).isoformat(),
        "data": {"payment": {"id": payment_id, "status": target.value, "amount": amount, "currency": currency,
                             "amount_refunded": refunded, "metadata": metadata}},
    })
    conn.execute("INSERT INTO outbox_events (id, payment_id, type, payload) VALUES (%s, %s, %s, %s)",
                 (event_id, payment_id, event_type, payload))
