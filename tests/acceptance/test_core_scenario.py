# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Core scenario end to end through HTTP: payment, signed webhooks, notification. Owner: Nurbol."""
import json

import pytest

from paybridge.notifications.signing import sign, verify
from paybridge.notifications.worker import deliver_next
from tests.conftest import MOCK_SECRET, idem, payment_body


def webhook(client, payment_id, kind, event_id, secret=MOCK_SECRET, tamper=False):
    body = json.dumps({"id": event_id, "type": kind, "payment_id": payment_id}).encode()
    header = sign(secret, body)
    return client.post("/webhooks/mock", content=body + b" " if tamper else body, headers={"Mock-Signature": header})


@pytest.fixture
def pending(client, auth):
    r = client.post("/v1/payments", json=payment_body(mock_scenario=None), headers=auth | idem())
    assert r.status_code == 201 and r.json()["status"] == "requires_action"
    assert r.json()["checkout_url"].endswith(r.json()["id"])
    return r.json()["id"]


def status(client, auth, payment_id):
    return client.get(f"/v1/payments/{payment_id}", headers=auth).json()["status"]


def test_payment_webhook_notification(client, auth, db, merchant, pending):
    assert webhook(client, pending, "charge.processing", "e1").json() == {"outcome": "applied"}
    assert webhook(client, pending, "charge.succeeded", "e2").json() == {"outcome": "applied"}
    history = client.get(f"/v1/payments/{pending}", headers=auth).json()["status_history"]
    assert [h["to_status"] for h in history] == ["requires_action", "processing", "succeeded"]
    assert [h["source"] for h in history] == ["api", "provider_webhook", "provider_webhook"]

    received = []
    while deliver_next(db, lambda url, body, signature: received.append((url, body, signature)) or (200, None)):
        pass
    for url, body, signature in received:
        assert url == merchant["webhook_url"]
        verify(merchant["signing_secret"], body, signature)
    events = [json.loads(body) for _, body, _ in received]
    assert [e["type"] for e in events] == ["payment.processing", "payment.succeeded"]
    assert events[-1]["data"]["payment"]["metadata"] == {"order_id": "1042"}
    log = client.get(f"/v1/payments/{pending}/notifications", headers=auth).json()["data"]
    assert [(n["status"], n["attempts"]) for n in log] == [("delivered", 1), ("delivered", 1)]


def test_declined_payment(client, auth, pending):
    webhook(client, pending, "charge.failed", "e1")
    assert status(client, auth, pending) == "failed"


def test_duplicate_webhook_changes_nothing(client, auth, db, pending):
    webhook(client, pending, "charge.processing", "e1")
    webhook(client, pending, "charge.succeeded", "e2")
    assert webhook(client, pending, "charge.succeeded", "e2").json() == {"outcome": "duplicate"}
    assert db.execute("SELECT count(*) FROM outbox_events").fetchone()[0] == 2


@pytest.mark.parametrize("attack", [{"secret": "wrong"}, {"tamper": True}])
def test_forged_webhook_is_rejected(client, auth, db, pending, attack):
    assert webhook(client, pending, "charge.processing", "e1", **attack).status_code == 400
    assert status(client, auth, pending) == "requires_action"
    assert db.execute("SELECT count(*) FROM provider_events").fetchone()[0] == 0


def test_late_webhook_cannot_change_a_canceled_payment(client, auth, pending):
    assert client.post(f"/v1/payments/{pending}/cancel", headers=auth | idem()).json()["status"] == "canceled"
    assert webhook(client, pending, "charge.processing", "e1").json() == {"outcome": "illegal_transition"}
    assert status(client, auth, pending) == "canceled"


def test_malformed_unknown_and_foreign_events(client, pending):
    for body in (b"[]", b"not json", b'{"id": 1}'):
        r = client.post("/webhooks/mock", content=body, headers={"Mock-Signature": sign(MOCK_SECRET, body)})
        assert r.status_code == 400
    assert webhook(client, pending, "something.new", "e1").json() == {"outcome": "ignored"}
    assert webhook(client, "pay_missing", "charge.failed", "e2").status_code == 404
