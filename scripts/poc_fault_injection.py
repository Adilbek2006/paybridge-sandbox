# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Proof of concept for risk R11: are merchant notifications ever lost?

Creates N payments, confirms each one with a provider event (every event is sent twice),
and delivers the notifications to a receiver that fails 30% of requests. The worker process
is killed twice in the middle of the run. Exit code 0 means that nothing was lost.

Run: python scripts/poc_fault_injection.py --events 1000
Needs DATABASE_URL of an empty test database (docker compose up -d db).
"""
import argparse
import json
import os
import random
import subprocess
import sys
import threading
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from paybridge.domain.state_machine import PaymentStatus  # noqa: E402
from paybridge.db import connect, create_schema  # noqa: E402
from paybridge.notifications import signing  # noqa: E402
from paybridge.notifications.ingest import apply_provider_event  # noqa: E402
from paybridge.services.merchants import create_merchant  # noqa: E402

KILL_AT = (0.25, 0.60)  # share of accepted notifications at which the worker is killed

received: Counter = Counter()
stats: Counter = Counter()
lock = threading.Lock()
rng = random.Random(2026)


class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        try:
            signing.verify(self.server.secret, body, self.headers["PayBridge-Signature"])
        except signing.InvalidSignature:
            with lock:
                stats["bad_signature"] += 1
            return self._reply(400)
        with lock:
            stats["requests"] += 1
            fail = rng.random() < 0.30
            if fail:
                stats["injected_failures"] += 1
            else:
                received[json.loads(body)["id"]] += 1
        # The answer is delayed a little so that a kill can hit a request in flight.
        time.sleep(0.002)
        self._reply(503 if fail else 200)

    def _reply(self, code):
        try:
            self.send_response(code)
            self.send_header("Content-Length", "0")
            self.end_headers()
        except OSError:
            pass  # the worker was killed and is no longer listening

    def log_message(self, *args):
        pass


def start_worker(dsn: str) -> subprocess.Popen:
    env = os.environ | {"DATABASE_URL": dsn, "PAYBRIDGE_BACKOFF_SCALE": "0.001",
                        "PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src")}
    return subprocess.Popen([sys.executable, "-m", "paybridge.notifications.worker"], env=env)


def run(dsn: str, events: int, timeout: float = 300) -> dict:
    received.clear()
    stats.clear()
    rng.seed(2026)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Receiver)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/webhook"
    worker = None
    try:
        with connect(dsn) as conn:
            create_schema(conn)
            if conn.execute("SELECT count(*) FROM payments").fetchone()[0]:
                sys.exit("The database already contains payments. Use an empty test database.")
            shop = create_merchant(conn, "PoC shop", url)
            server.secret = shop["signing_secret"]
            started = time.monotonic()
            outcomes: Counter = Counter()
            for i in range(events):
                pid = f"pay_poc_{i:06d}"
                conn.execute("INSERT INTO payments (id, merchant_id, status, amount, currency, provider) "
                             "VALUES (%s, %s, 'processing', 1000, 'KZT', 'mock')", (pid, shop["id"]))
                for _ in range(2):  # providers may send the same event twice
                    outcomes[apply_provider_event(conn, "mock", f"prov_{i}", pid, PaymentStatus.SUCCEEDED)] += 1

            worker, kills = start_worker(dsn), 0
            while time.monotonic() - started < timeout:
                with lock:
                    accepted = len(received)
                if kills < len(KILL_AT) and accepted >= events * KILL_AT[kills]:
                    worker.kill()
                    worker.wait()
                    kills += 1
                    worker = start_worker(dsn)
                if conn.execute("SELECT count(*) FROM outbox_events WHERE status = 'pending'").fetchone()[0] == 0:
                    break
                time.sleep(0.01)
            queued = {r[0] for r in conn.execute("SELECT id FROM outbox_events")}
            by_status = dict(conn.execute("SELECT status, count(*) FROM outbox_events GROUP BY status").fetchall())
            return {
                "events": events,
                "provider_events_applied": outcomes["applied"],
                "provider_duplicates_ignored": outcomes["duplicate"],
                "notifications_queued": len(queued),
                "outbox_status": by_status,
                "worker_kills": kills,
                "http_requests": stats["requests"],
                "injected_failures": stats["injected_failures"],
                "bad_signatures": stats["bad_signature"],
                "lost": len(queued - set(received)) + (events - len(queued)),
                "repeated_deliveries": sum(n - 1 for n in received.values()),
                "seconds": round(time.monotonic() - started, 1),
            }
    finally:
        if worker is not None:
            worker.kill()
            worker.wait()
        server.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--events", type=int, default=1000)
    result = run(os.environ["DATABASE_URL"], parser.parse_args().events)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["lost"] == 0 and result["worker_kills"] == 2 else 1)
