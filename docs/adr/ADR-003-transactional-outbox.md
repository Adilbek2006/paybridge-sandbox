# ADR-003: Transactional outbox for outbound notifications

- **Status:** Accepted (2026-10-20)
- **Context:** A payment status change must always result in a notification to the merchant
  (FR-12, NFR-02). Writing to the DB and calling the merchant (or a broker) in the same
  request is a dual write that can lose events if the process crashes between the two [S7].
- **Decision:** On every status change, insert an `outbox_events` row in the same
  transaction. A worker selects due rows with `FOR UPDATE SKIP LOCKED`, sends a signed HTTP
  POST, records a `delivery_attempts` row and reschedules failures with exponential back-off
  (30 s, 2 min, 10 min, 30 min, 2 h, 6 h, 12 h: 7 pauses between 8 attempts, about 20.7 h).
- **Consequences:** + no lost events; + no message broker to operate; – at-least-once
  delivery, so merchants must de-duplicate by `event.id` (documented in the API guide).
- **Alternatives:**

| Option | Advantage | Why not chosen |
|---|---|---|
| Call the merchant inside the webhook request | No worker | A crash after the commit loses the notification; a slow merchant delays our answer to the provider |
| Message broker (RabbitMQ, Kafka) | High throughput, ready retry tools | Still a dual write between database and broker; one more service to run |
| Change data capture (Debezium) | No outbox code | Needs Kafka Connect; much more complex than the problem |

- **Confirmed by the proof of concept (27.12.2026):** 1 000 events, 30% injected failures, worker
  killed twice: 0 lost, 1 delivered twice (Section 9.7).
- **Correction (27.12.2026):** the first version listed 8 pauses, which means 9 attempts and
  contradicts FR-13. The list now has 7 pauses.
