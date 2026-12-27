# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Apply a verified provider event (FR-10, FR-11, FR-12; ADR-003). Owner: Nurbol.

Everything happens in ONE database transaction: remember the event id, change the
payment status, write the history row and queue the merchant notification. A crash at
any point leaves either all four changes or none of them.
"""
import psycopg

from ..domain.state_machine import InvalidTransition, PaymentStatus, ensure_transition
from ..services.transitions import change_status


class UnknownPayment(Exception):
    pass


def apply_provider_event(conn: psycopg.Connection, provider: str, event_id: str,
                         payment_id: str, target: PaymentStatus) -> str:
    """Returns 'applied', 'duplicate' or 'illegal_transition'."""
    with conn.transaction():
        # The row lock serialises concurrent events of the same payment.
        row = conn.execute("SELECT status FROM payments WHERE id = %s AND provider = %s FOR UPDATE",
                           (payment_id, provider)).fetchone()
        if row is None:
            raise UnknownPayment(payment_id)
        current = PaymentStatus(row[0])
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
        if outcome == "applied":
            change_status(conn, payment_id, current, target, "provider_webhook")
        return outcome
