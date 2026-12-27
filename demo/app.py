# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Demo shop and MockPay checkout page. Not part of the product: it plays the two outside
parties of the core scenario, the merchant's shop and the payment provider. Owner: Nurbol."""
import json
import os
import uuid
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse

from paybridge.notifications.signing import InvalidSignature, sign, verify

API = os.environ["PAYBRIDGE_URL"]
API_KEY = os.environ["SHOP_API_KEY"]
SIGNING_SECRET = os.environ["SHOP_SIGNING_SECRET"]
MOCK_SECRET = os.environ["MOCK_WEBHOOK_SECRET"]
PAGES = Path(__file__).parent

app = FastAPI(title="PayBridge demo shop", docs_url=None)
http = httpx.Client(base_url=API, timeout=10)
orders: dict[str, dict] = {}   # payment id -> the shop's own record
shop = {"online": True}


def call_api(method: str, path: str, body: dict | None = None, key: str | None = None) -> httpx.Response:
    headers = {"Authorization": f"Bearer {API_KEY}"} | ({"Idempotency-Key": key} if key else {})
    return http.request(method, path, json=body, headers=headers)


def order(payment_id: str) -> dict:
    if payment_id not in orders:
        raise HTTPException(404, "Unknown order")
    return orders[payment_id]


@app.get("/")
def shop_page():
    return FileResponse(PAGES / "shop.html")


@app.get("/mockpay/{payment_id}")
def checkout_page(payment_id: str):
    return FileResponse(PAGES / "mockpay.html")


@app.post("/shop/orders")
def create_order():
    number, key = str(1001 + len(orders)), str(uuid.uuid4())
    body = {"amount": 1500000, "currency": "KZT", "provider": "mock", "return_url": "http://127.0.0.1:9000/",
            "description": "Headphones", "metadata": {"order_id": number}}
    response = call_api("POST", "/v1/payments", body, key)
    payment = response.json()
    if response.status_code != 201:
        return JSONResponse(payment, response.status_code)
    orders[payment["id"]] = {"number": number, "state": "waiting for payment", "key": key, "body": body, "received": []}
    return payment


@app.post("/shop/orders/{payment_id}/repeat")
def repeat_request(payment_id: str):
    """The shop did not get the answer (network error) and sends the same request again."""
    record = order(payment_id)
    same = call_api("POST", "/v1/payments", record["body"], record["key"]).json()["id"] == payment_id
    total = len(call_api("GET", "/v1/payments").json()["data"])
    return {"message": f"Same payment returned: {same}. Payments in the database: {total}, orders: {len(orders)}."}


@app.post("/shop/orders/{payment_id}/refund")
def refund(payment_id: str):
    order(payment_id)
    answer = call_api("POST", f"/v1/payments/{payment_id}/refunds", {}, str(uuid.uuid4()))
    return {"message": f"PayBridge answered {answer.status_code}: {answer.json().get('detail') or answer.json()['status']}"}


@app.post("/shop/power")
def power():
    shop["online"] = not shop["online"]
    return shop


@app.post("/shop/webhook")
async def receive(request: Request):
    """The merchant's side: check the signature, ignore repeated event ids."""
    if not shop["online"]:
        return JSONResponse({"error": "shop is down"}, 503)
    body = await request.body()
    try:
        verify(SIGNING_SECRET, body, request.headers.get("PayBridge-Signature"))
    except InvalidSignature:
        return JSONResponse({"error": "invalid signature"}, 400)
    event = json.loads(body)
    record = orders.get(event["data"]["payment"]["id"])
    if record and event["id"] not in record["received"]:
        record["received"].append(event["id"])
        record["state"] = {"succeeded": "PAID", "failed": "payment declined", "refunded": "refunded"}.get(
            event["data"]["payment"]["status"], record["state"])
    return {"ok": True}


@app.get("/shop/state")
def state():
    result = []
    for payment_id, record in reversed(orders.items()):
        result.append({"number": record["number"], "state": record["state"], "received": len(record["received"]),
                       "payment": call_api("GET", f"/v1/payments/{payment_id}").json(),
                       "notifications": call_api("GET", f"/v1/payments/{payment_id}/notifications").json()["data"]})
    return {"online": shop["online"], "orders": result}


def send_event(payment_id: str, kind: str, event_id: str, secret: str = MOCK_SECRET) -> str:
    body = json.dumps({"id": event_id, "type": kind, "payment_id": payment_id}).encode()
    answer = http.post("/webhooks/mock", content=body, headers={"Mock-Signature": sign(secret, body)})
    return f"{kind} -> {answer.status_code} {answer.json().get('outcome') or answer.json()['title']}"


@app.post("/mockpay/{payment_id}/{action}")
def provider(payment_id: str, action: str):
    """MockPay reports the result only through signed webhooks, as Stripe and PayPal do."""
    order(payment_id)
    event = f"mock_evt_{payment_id}"
    if action == "forged":
        return {"log": [send_event(payment_id, "charge.succeeded", "evt_forged", "attacker_secret")]}
    if action not in ("pay", "decline", "duplicate"):
        raise HTTPException(404, "Unknown action")
    if action == "decline":
        return {"log": [send_event(payment_id, "charge.failed", event + "_failed")]}
    log = [send_event(payment_id, "charge.processing", event + "_1")]
    for _ in range(3 if action == "duplicate" else 1):
        log.append(send_event(payment_id, "charge.succeeded", event + "_2"))
    return {"log": log}
