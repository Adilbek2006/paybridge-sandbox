"""NFR-02, NFR-04: short version of the M3 experiment, run on every pull request."""
from scripts.poc_fault_injection import run


def test_no_notification_is_lost_when_the_worker_is_killed_twice(dsn):
    result = run(dsn, events=100, timeout=60)
    assert result["worker_kills"] == 2
    assert result["injected_failures"] > 0
    assert result["bad_signatures"] == 0
    assert result["lost"] == 0
    assert result["outbox_status"] == {"delivered": 100}
