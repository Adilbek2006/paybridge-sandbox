# ADR-004: The worker holds a row lock while it delivers an event

- **Status:** Accepted for the MVP (2026-12-27)
- **Context:** Several workers may run at once, and a worker may die at any moment, including
  during an HTTP request (FR-13, NFR-02, NFR-04). The worker must "own" an event while it sends it,
  and the ownership must end when the worker dies.
- **Decision:** Select one due event with `FOR UPDATE SKIP LOCKED`, send it, store the result and
  commit, all in one transaction. If the process dies, PostgreSQL closes the connection and
  releases the lock; the event is still `pending`.
- **Alternatives:**

| Option | Advantage | Why not chosen now |
|---|---|---|
| Lease: set `status = sending`, `locked_until = now() + 60 s`, commit, send, commit | No transaction stays open during HTTP | Needs a clean-up rule for expired leases; a slow request can outlive its lease and be sent twice |
| Session-level advisory lock per event | No row lock | The lock is not tied to the row, so forgetting to release it is easy |

- **Consequences:** + no recovery code at all; + simple to test; – one database transaction stays open
  for up to 10 s (HTTP timeout) per worker; – one worker sends one event at a time, so throughput
  is raised by starting more workers; – a crash after the merchant answered but before the commit
  repeats the delivery, so merchants must de-duplicate by `event.id`; – an attempt interrupted by a
  crash leaves no `delivery_attempts` row.
- **Review trigger:** switch to leases if more than 10 workers are needed.
