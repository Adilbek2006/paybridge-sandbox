# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""HMAC-SHA256 webhook signatures (FR-10, FR-12). Owner: Nurbol.

Header format: "t=<unix time>,v1=<hex HMAC-SHA256(secret, '<t>.<raw body>')>".
Stripe uses the same scheme for `Stripe-Signature` [G2], so one function verifies
inbound Stripe webhooks and signs PayBridge's own outbound notifications.
"""
import hashlib
import hmac
import time

TOLERANCE_SECONDS = 300  # older signatures are rejected as possible replays


class InvalidSignature(Exception):
    pass


def _digest(secret: str, timestamp: int, body: bytes) -> str:
    return hmac.new(secret.encode(), f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()


def sign(secret: str, body: bytes, timestamp: int | None = None) -> str:
    timestamp = int(time.time()) if timestamp is None else timestamp
    return f"t={timestamp},v1={_digest(secret, timestamp, body)}"


def verify(secret: str, body: bytes, header: str | None, now: int | None = None) -> None:
    """Raises InvalidSignature unless the header is a fresh, valid signature of the body."""
    now = int(time.time()) if now is None else now
    parts = [item.strip().split("=", 1) for item in (header or "").split(",") if "=" in item]
    timestamps = [value for name, value in parts if name == "t"]
    signatures = [value for name, value in parts if name == "v1"]
    if len(timestamps) != 1 or not signatures or not timestamps[0].isascii() or not timestamps[0].isdigit():
        raise InvalidSignature("malformed signature header")
    timestamp = int(timestamps[0])
    if abs(now - timestamp) > TOLERANCE_SECONDS:
        raise InvalidSignature("timestamp outside tolerance")
    expected = _digest(secret, timestamp, body).encode()
    # compare_digest: constant time, so the comparison does not leak the signature
    if not any(hmac.compare_digest(expected, s.encode()) for s in signatures):
        raise InvalidSignature("signature mismatch")
