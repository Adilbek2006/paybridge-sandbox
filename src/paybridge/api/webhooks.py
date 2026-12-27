# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Inbound provider webhooks (FR-10, FR-11). Owner: Nurbol."""
import json
import os

import psycopg
from fastapi import APIRouter, Depends, Request
from starlette.concurrency import run_in_threadpool

from ..db import get_conn
from ..domain.state_machine import PaymentStatus
from ..notifications.ingest import UnknownPayment, apply_provider_event
from ..notifications.signing import InvalidSignature, verify
from .errors import problem

router = APIRouter()

# Provider event type -> our status. Unknown types are accepted and ignored.
MOCK_EVENTS = {
    "charge.processing": PaymentStatus.PROCESSING,
    "charge.succeeded": PaymentStatus.SUCCEEDED,
    "charge.failed": PaymentStatus.FAILED,
}


@router.post("/webhooks/mock", tags=["Provider webhooks"])
async def mock_webhook(request: Request, conn: psycopg.Connection = Depends(get_conn)):
    body = await request.body()  # the signature covers the raw bytes, so verify before parsing
    try:
        verify(os.environ["MOCK_WEBHOOK_SECRET"], body, request.headers.get("Mock-Signature"))
    except InvalidSignature as exc:
        return problem(400, "Invalid signature", str(exc), "invalid-signature")
    try:
        event = json.loads(body)
        event_id, kind, payment_id = str(event["id"]), event["type"], str(event["payment_id"])
    except (ValueError, KeyError, TypeError):
        return problem(400, "Malformed event", "Expected id, type and payment_id", "malformed-event")
    target = MOCK_EVENTS.get(kind) if isinstance(kind, str) else None
    if target is None:
        return {"outcome": "ignored"}
    try:
        return {"outcome": await run_in_threadpool(apply_provider_event, conn, "mock", event_id, payment_id, target)}
    except UnknownPayment:
        return problem(404, "Not found", "Unknown payment", "not-found")
