# ADR-005: The idempotency key and the payment are saved in one transaction

- **Status:** Accepted for the MVP (2026-12-27)
- **Context:** A client that got no answer sends the same `POST` again. Two identical requests may also
  arrive at the same moment. Only one payment may be created (FR-08, NFR-02), also when the API dies.
- **Decision:** `INSERT … ON CONFLICT DO NOTHING` into `idempotency_keys` (primary key: merchant, endpoint, key),
  then create the payment and store the answer, all in one transaction. A parallel request waits on the primary key
  until the first one commits, then returns the stored answer. A different body with the same key gives `422`.
- **Alternatives:**

| Option | Advantage | Why not chosen now |
|---|---|---|
| Lock in the memory of the API process | Simple (it was in the first prototype) | Does not work with two processes; lost after a restart |
| Save the key first with the state "in progress", commit, then work | No open transaction during the work | After a crash the key stays "in progress", so clean-up rules are needed |
| Redis | Fast | One more service; the key and the payment cannot be saved together |

- **Consequences:** + a crash leaves neither a key nor a payment, so the client can safely retry; + no clean-up code
  for crashes; – the database connection is busy during the provider call; – a real provider may create a payment
  just before our crash, so DIP-27 and DIP-28 must send our key to Stripe and PayPal too; – old keys are not
  deleted yet (24 h rule of the API contract).
- **Evidence:** `tests/acceptance/test_idempotency.py`: 1 000 requests with 100 keys → 100 payments; crash test.
- **Review trigger:** provider calls longer than 1 s, or more than 50 requests per second.
