# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""FR-11, FR-12, FR-13, NFR-02, NFR-04 on PostgreSQL. Owner: Nurbol."""
import json
from concurrent.futures import ThreadPoolExecutor

import psycopg
import pytest


from paybridge.domain.state_machine import PaymentStatus as S
from paybridge.notifications.ingest import UnknownPayment, apply_provider_event
from paybridge.notifications.signing import verify
from paybridge.notifications.worker import BACKOFF_SECONDS, MAX_ATTEMPTS, deliver_next

pytestmark = pytest.mark.usefixtures("processing_payment")


def count(db, table):
    return db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]


def outbox(db):
    return db.execute("SELECT status, attempts FROM outbox_events").fetchone()


def make_due(db):
    db.execute("UPDATE outbox_events SET next_attempt_at = now()")


def answer(code):
    return lambda url, body, signature: (code, None if code == 200 else f"HTTP {code}")


def test_event_changes_status_and_queues_one_signed_notification(db, merchant):
    assert apply_provider_event(db, "stripe", "e1", "pay_1", S.SUCCEEDED) == "applied"
    sent = []
    assert deliver_next(db, lambda *a: sent.append(a) or (200, None))
    url, body, signature = sent[0]
    verify(merchant["signing_secret"], body, signature)
    assert url == "http://shop.test/hook"
    assert json.loads(body)["data"]["payment"] == {
        "id": "pay_1", "status": "succeeded", "amount": 1000, "currency": "KZT", "amount_refunded": 0, "metadata": {}}
    assert outbox(db) == ("delivered", 1)
    assert deliver_next(db, answer(200)) is False


def test_ten_parallel_duplicates_change_the_status_once(db, dsn):
    def send(_):
        with psycopg.connect(dsn, autocommit=True) as conn:
            return apply_provider_event(conn, "stripe", "e1", "pay_1", S.SUCCEEDED)
    with ThreadPoolExecutor(10) as pool:
        results = list(pool.map(send, range(10)))
    assert sorted(results) == ["applied"] + ["duplicate"] * 9
    assert count(db, "status_history") == count(db, "outbox_events") == 1


def test_illegal_transition_is_recorded_but_not_applied(db):
    apply_provider_event(db, "stripe", "e1", "pay_1", S.FAILED)
    assert apply_provider_event(db, "stripe", "e2", "pay_1", S.SUCCEEDED) == "illegal_transition"
    assert db.execute("SELECT status FROM payments").fetchone()[0] == "failed"
    assert count(db, "outbox_events") == 1 and count(db, "provider_events") == 2


def test_unknown_payment_leaves_no_trace(db):
    with pytest.raises(UnknownPayment):
        apply_provider_event(db, "stripe", "e1", "pay_missing", S.SUCCEEDED)
    assert count(db, "provider_events") == 0


def test_failure_while_queueing_rolls_back_the_status_change(db):
    db.execute("ALTER TABLE outbox_events ADD CONSTRAINT broken CHECK (false)")
    with pytest.raises(psycopg.errors.CheckViolation):
        apply_provider_event(db, "stripe", "e1", "pay_1", S.SUCCEEDED)
    assert db.execute("SELECT status FROM payments").fetchone()[0] == "processing"
    assert count(db, "provider_events") == count(db, "status_history") == 0


def test_three_failures_then_delivered_on_fourth_attempt(db):
    apply_provider_event(db, "stripe", "e1", "pay_1", S.SUCCEEDED)
    for number, code in enumerate((500, 503, None), start=1):
        assert deliver_next(db, answer(code))
        wait = db.execute("SELECT extract(epoch FROM next_attempt_at - now()) FROM outbox_events").fetchone()[0]
        assert float(wait) == pytest.approx(BACKOFF_SECONDS[number - 1], abs=5)
        assert deliver_next(db, answer(200)) is False  # not due yet
        make_due(db)
    deliver_next(db, answer(200))
    assert outbox(db) == ("delivered", 4)
    codes = [r[0] for r in db.execute("SELECT http_status FROM delivery_attempts ORDER BY id")]
    assert codes == [500, 503, None, 200]


def test_event_is_marked_failed_after_eight_attempts_within_24_hours(db):
    apply_provider_event(db, "stripe", "e1", "pay_1", S.SUCCEEDED)
    for _ in range(MAX_ATTEMPTS):
        assert deliver_next(db, answer(500))
        make_due(db)
    assert outbox(db) == ("failed", 8)
    assert deliver_next(db, answer(200)) is False
    assert sum(BACKOFF_SECONDS) < 24 * 3600


def test_two_workers_never_take_the_same_event(db, dsn):
    apply_provider_event(db, "stripe", "e1", "pay_1", S.SUCCEEDED)

    def send_while_second_worker_looks(url, body, signature):
        with psycopg.connect(dsn, autocommit=True) as second:
            assert deliver_next(second, answer(200)) is False
        return 200, None
    assert deliver_next(db, send_while_second_worker_looks)
    assert count(db, "delivery_attempts") == 1


def test_event_survives_a_worker_crash_during_delivery(db, dsn):
    apply_provider_event(db, "stripe", "e1", "pay_1", S.SUCCEEDED)

    def crash(*_):
        raise KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt):
        deliver_next(db, crash)
    assert outbox(db) == ("pending", 0)
    with psycopg.connect(dsn, autocommit=True) as restarted:
        assert deliver_next(restarted, answer(200))
    assert outbox(db) == ("delivered", 1)
