# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""PayBridge API (FR-01...FR-04, FR-06...FR-14, FR-18)."""
from contextlib import asynccontextmanager

import psycopg
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .api import webhooks
from .api.deps import current_merchant, require_admin
from .api.errors import problem
from .db import connect, create_schema, get_conn
from .domain.models import CreateMerchantRequest, CreatePaymentRequest, Payment, RefundRequest
from .domain.state_machine import InvalidTransition
from .providers.base import ProviderError
from .services import merchants, payments
from .services.idempotency import IdempotencyConflict, run_once
from .services.payments import PaymentNotFound, RefundTooLarge


@asynccontextmanager
async def lifespan(_: FastAPI):
    with connect() as conn:
        create_schema(conn)
    yield


app = FastAPI(title="PayBridge Sandbox API", version="0.2.0", lifespan=lifespan)
app.include_router(webhooks.router)


@app.exception_handler(HTTPException)
async def http_error(_: Request, exc: HTTPException):
    return problem(exc.status_code, "Unauthorized" if exc.status_code == 401 else "Error", str(exc.detail), "http")


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError):
    return problem(422, "Validation error", str(exc.errors()[0].get("msg")), "validation")


def _view(payment: Payment, history: bool = False) -> dict:
    return payment.model_dump(mode="json", exclude={"merchant_id"} if history else {"merchant_id", "status_history"})


def _run_idempotent(conn, merchant: str, endpoint: str, key: str | None, body: dict, action) -> JSONResponse:
    if not key or not (8 <= len(key) <= 255):
        return problem(422, "Idempotency-Key required", "Send an Idempotency-Key header (8-255 chars)",
                       "idempotency-key-required")

    def guarded() -> tuple[int, dict]:
        try:
            with conn.transaction():  # savepoint: an error undoes the action but keeps the stored answer
                return action()
        except PaymentNotFound:
            return 404, _err(404, "Not found", "Payment not found", "not-found")
        except InvalidTransition as exc:
            return 409, _err(409, "Invalid state transition", str(exc), "invalid-transition")
        except RefundTooLarge as exc:
            return 422, _err(422, "Refund exceeds refundable amount", str(exc), "refund-too-large")
        except ProviderError as exc:
            return 502, _err(502, "Provider error", str(exc), "provider-error")
        except ValueError as exc:
            return 422, _err(422, "Unsupported provider", str(exc), "unsupported-provider")

    try:
        status, content = run_once(conn, merchant, endpoint, key, body, guarded)
    except IdempotencyConflict:
        return problem(422, "Idempotency key reused with different parameters",
                       f"The key '{key[:8]}…' was used for a request with a different body", "idempotency-key-reused")
    media = "application/problem+json" if status >= 400 else "application/json"
    return JSONResponse(status_code=status, content=content, media_type=media)


def _err(status: int, title: str, detail: str, slug: str) -> dict:
    return {"type": f"https://paybridge.dev/errors/{slug}", "title": title, "status": status, "detail": detail}


@app.get("/health", tags=["System"])
def health():
    return {"status": "ok"}


@app.get("/ready", tags=["System"])
def ready():
    try:
        with connect() as conn:
            conn.execute("SELECT 1")
    except psycopg.OperationalError:
        return problem(503, "Not ready", "Database is not reachable", "not-ready")
    return {"status": "ready"}


@app.post("/admin/merchants", status_code=201, tags=["Admin"], dependencies=[Depends(require_admin)])
def create_merchant(req: CreateMerchantRequest, conn: psycopg.Connection = Depends(get_conn)):
    return merchants.create_merchant(conn, req.name, str(req.webhook_url) if req.webhook_url else None)


@app.post("/v1/payments", status_code=201, tags=["Payments"])
def create_payment(req: CreatePaymentRequest, merchant: str = Depends(current_merchant),
                   conn: psycopg.Connection = Depends(get_conn), idempotency_key: str | None = Header(default=None)):
    return _run_idempotent(conn, merchant, "create_payment", idempotency_key, req.model_dump(mode="json"),
                           lambda: (201, _view(payments.create(conn, merchant, req))))


@app.get("/v1/payments", tags=["Payments"])
def list_payments(merchant: str = Depends(current_merchant), conn: psycopg.Connection = Depends(get_conn)):
    return {"data": [_view(p) for p in payments.list_payments(conn, merchant)], "next_cursor": None}


@app.get("/v1/payments/{payment_id}", tags=["Payments"])
def get_payment(payment_id: str, merchant: str = Depends(current_merchant),
                conn: psycopg.Connection = Depends(get_conn)):
    try:
        return _view(payments.get(conn, merchant, payment_id), history=True)
    except PaymentNotFound:
        return problem(404, "Not found", f"Payment {payment_id} not found", "not-found")


@app.get("/v1/payments/{payment_id}/notifications", tags=["Payments"])
def get_notifications(payment_id: str, merchant: str = Depends(current_merchant),
                      conn: psycopg.Connection = Depends(get_conn)):
    try:
        return {"data": payments.notifications(conn, merchant, payment_id)}
    except PaymentNotFound:
        return problem(404, "Not found", f"Payment {payment_id} not found", "not-found")


@app.post("/v1/payments/{payment_id}/cancel", tags=["Payments"])
def cancel_payment(payment_id: str, merchant: str = Depends(current_merchant),
                   conn: psycopg.Connection = Depends(get_conn), idempotency_key: str | None = Header(default=None)):
    return _run_idempotent(conn, merchant, f"cancel:{payment_id}", idempotency_key, {},
                           lambda: (200, _view(payments.cancel(conn, merchant, payment_id))))


@app.post("/v1/payments/{payment_id}/refunds", status_code=201, tags=["Refunds"])
def refund_payment(payment_id: str, req: RefundRequest, merchant: str = Depends(current_merchant),
                   conn: psycopg.Connection = Depends(get_conn), idempotency_key: str | None = Header(default=None)):
    def action():
        p = payments.refund(conn, merchant, payment_id, req.amount)
        return 201, {"payment_id": p.id, "status": p.status.value, "amount_refunded": p.amount_refunded}
    return _run_idempotent(conn, merchant, f"refund:{payment_id}", idempotency_key, req.model_dump(mode="json"), action)
