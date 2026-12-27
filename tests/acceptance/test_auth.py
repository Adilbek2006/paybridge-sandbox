# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""FR-01, FR-02, FR-18. Owner: Adilbek (auth), Nurbol (health)."""
import psycopg

from paybridge.services.merchants import create_merchant
from tests.conftest import ADMIN_TOKEN, OTHER_KEY, idem, payment_body


def test_new_key_works_and_only_its_hash_is_stored(client, db):
    r = client.post("/admin/merchants", json={"name": "New shop"}, headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    assert r.status_code == 201
    key = r.json()["api_key"]
    assert client.get("/v1/payments", headers={"Authorization": f"Bearer {key}"}).status_code == 200
    rows = db.execute("SELECT * FROM merchants").fetchall()
    assert key not in str(rows)


def test_admin_token_is_required(client):
    for headers in ({}, {"Authorization": "Bearer wrong"}):
        assert client.post("/admin/merchants", json={"name": "x"}, headers=headers).status_code == 401


def test_wrong_key_is_rejected(client):
    assert client.get("/v1/payments", headers={"Authorization": "Bearer wrong"}).status_code == 401


def test_another_merchants_payment_is_not_found(client, auth, db):
    create_merchant(db, "Other shop", None, OTHER_KEY)
    other = {"Authorization": f"Bearer {OTHER_KEY}"}
    pid = client.post("/v1/payments", json=payment_body(), headers=auth | idem()).json()["id"]
    assert client.get(f"/v1/payments/{pid}", headers=other).status_code == 404
    assert client.get(f"/v1/payments/{pid}/notifications", headers=other).status_code == 404
    assert client.post(f"/v1/payments/{pid}/cancel", headers=other | idem()).status_code == 404
    assert client.get("/v1/payments", headers=other).json()["data"] == []


def test_health_and_readiness(client, monkeypatch):
    assert client.get("/health").status_code == client.get("/ready").status_code == 200

    def down(*_):
        raise psycopg.OperationalError("down")
    monkeypatch.setattr("paybridge.main.connect", down)
    assert client.get("/health").status_code == 200
    assert client.get("/ready").status_code == 503
