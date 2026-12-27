# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Start the whole prototype without Docker:  python scripts/demo.py
Self-check without a browser:              python scripts/demo.py --check
Owner: Nurbol.
"""
import os
import secrets
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

import httpx
import psycopg

from paybridge.db import connect, create_schema
from paybridge.localpg import start
from paybridge.services.merchants import create_merchant

ROOT = Path(__file__).resolve().parents[1]
API, SHOP = "http://127.0.0.1:8000", "http://127.0.0.1:9000"


def port_is_busy(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


def prepare_database(url: str) -> str:
    """Every run starts with an empty schema called 'demo'."""
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute("DROP SCHEMA IF EXISTS demo CASCADE")
        conn.execute("CREATE SCHEMA demo")
    return psycopg.conninfo.make_conninfo(url, options="-c search_path=demo")


def wait_until(what: str, condition, seconds: float = 30) -> None:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        try:
            if condition():
                return
        except httpx.TransportError:
            pass
        time.sleep(0.2)
    raise SystemExit(f"FAILED: {what}")


def check(dsn: str) -> None:
    """The live demonstration as an automatic test."""
    def post(path: str) -> dict:
        return httpx.post(SHOP + path, timeout=10).json()

    def state(index: int = 0) -> dict:
        return httpx.get(SHOP + "/shop/state", timeout=10).json()["orders"][index]

    def step(name: str, condition) -> None:
        wait_until(name, condition)
        print("ok  ", name)

    pid = post("/shop/orders")["id"]
    step("payment created, waiting for the customer", lambda: state()["payment"]["status"] == "requires_action")
    step("same request again returns the same payment", lambda: "returned: True" in post(f"/shop/orders/{pid}/repeat")["message"])
    step("forged webhook rejected with 400", lambda: " 400 " in post(f"/mockpay/{pid}/forged")["log"][0])
    log = post(f"/mockpay/{pid}/duplicate")["log"]
    step("webhook sent 3 times, applied once", lambda: sum("applied" in x for x in log[1:]) == 1 and len(log) == 4)
    step("shop received the signed notification: PAID", lambda: state()["state"] == "PAID" and state()["received"] == 2)
    post("/shop/power")
    pid = post("/shop/orders")["id"]
    post(f"/mockpay/{pid}/pay")
    step("shop is off: delivery fails and is retried", lambda: state()["notifications"][-1]["attempts"] >= 1)
    post("/shop/power")
    step("shop is on again: PAID without any manual action", lambda: state()["state"] == "PAID")
    with connect(dsn) as conn:
        lost = conn.execute("SELECT count(*) FROM outbox_events WHERE status <> 'delivered'").fetchone()[0]
    print(f"RESULT: PASS, notifications not delivered: {lost}")
    if lost:
        raise SystemExit(1)


def main() -> None:
    for port in (8000, 9000):
        if port_is_busy(port):
            raise SystemExit(f"Port {port} is busy. Close the other program (or the previous demo) and try again.")
    server, url = None, os.getenv("DATABASE_URL")
    if not url:
        print("Starting PostgreSQL (the first start takes up to a minute)...")
        server, url = start(ROOT / ".demo" / "postgres")
    dsn = prepare_database(url)
    with connect(dsn) as conn:
        create_schema(conn)
        shop = create_merchant(conn, "Demo shop", SHOP + "/shop/webhook")
    env = {**os.environ, "DATABASE_URL": dsn, "PAYBRIDGE_BACKOFF_SCALE": "0.1",  # first retry after 3 s, not 30 s
           "MOCK_WEBHOOK_SECRET": "whsec_mock_" + secrets.token_hex(16), "MOCK_CHECKOUT_URL": SHOP + "/mockpay",
           "PAYBRIDGE_URL": API, "SHOP_API_KEY": shop["api_key"], "SHOP_SIGNING_SECRET": shop["signing_secret"]}
    uvicorn = [sys.executable, "-m", "uvicorn", "--log-level", "warning", "--port"]
    processes = [subprocess.Popen(cmd, cwd=ROOT, env=env) for cmd in (
        [*uvicorn, "8000", "paybridge.main:app"],
        [*uvicorn, "9000", "demo.app:app"],
        [sys.executable, "-m", "paybridge.notifications.worker"])]
    try:
        wait_until("the API did not start", lambda: httpx.get(API + "/ready").status_code == 200)
        wait_until("the demo shop did not start", lambda: httpx.get(SHOP + "/shop/state").status_code == 200)
        if "--check" in sys.argv:
            check(dsn)
            return
        print(f"\nDemo shop: {SHOP}\nAPI docs:  {API}/docs\nPress Ctrl+C to stop.")
        webbrowser.open(SHOP)
        while all(p.poll() is None for p in processes):
            time.sleep(0.5)
        raise SystemExit("One of the processes stopped. See the error above.")
    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        for p in processes:
            p.terminate()
        for p in processes:
            p.wait(timeout=10)
        if server:
            server.cleanup()


if __name__ == "__main__":
    main()
