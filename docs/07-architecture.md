# 7. Architecture and Diagrams

All diagrams are kept as editable PlantUML sources in `diagrams/src/*.puml` and exported to
PNG/SVG in `diagrams/export/`. To regenerate: `make diagrams` (requires Java) or open the
`.puml` file in the PlantUML plugin of VS Code / IntelliJ, or at plantuml.com.

## 7.1 Architectural overview

PayBridge is a **modular monolith** with **two processes** sharing one PostgreSQL database
(ADR-001):

1. **API process** (FastAPI, Uvicorn) — serves the REST API `/v1/*`, inbound provider
   webhooks `/webhooks/{provider}`, and the admin dashboard `/admin/*`.
2. **Worker process** — delivers outbound notifications from the outbox table with retries,
   and (optionally) runs the reconciliation job.

Main architectural principles:

| Principle | How it is applied | Related requirements |
|---|---|---|
| Ports and adapters | The payment module depends only on the `PaymentProvider` interface; Stripe, PayPal and Mock are adapters | FR-07, NFR-05 |
| Single source of truth | The payment status is changed only through the state machine; every change is written to `status_history` | FR-11, FR-15 |
| Idempotent writes | `Idempotency-Key` stored with a unique constraint `(merchant_id, key)` and a hash of the request body | FR-08, NFR-02 |
| Transactional outbox | Status change and outbound event are committed in one DB transaction; the worker delivers at-least-once | FR-12, FR-13, NFR-02, NFR-04 |
| Verify, then trust | Provider webhooks are verified (signature + timestamp) before any state change; duplicates are rejected by `(provider, event_id)` primary key | FR-10, FR-11, NFR-03 |
| No card data | Payers enter card data only on provider-hosted pages | NFR-03, [G5] |

## 7.2 System context diagram

![System context](../diagrams/export/system-context.png)

PayBridge sits between client systems and payment providers. Payers never interact with
PayBridge directly — only with provider-hosted pages.

## 7.3 Use case diagram

![Use case diagram](../diagrams/export/use-case.png)

Each use case references the functional requirements it implements (Section 6).

## 7.4 Component diagram (draft)

![Component diagram](../diagrams/export/component.png)

| Component | Responsibility | Owner |
|---|---|---|
| Auth & API keys | Bearer-key authentication, merchant scoping | Adilbek |
| Idempotency middleware | Reserve key, compare request hash, replay stored response | Adilbek |
| Payments module | Create/get/list/cancel; state machine; status history | Adilbek |
| Refunds | Refund rules and calls through the provider interface | Adilbek |
| Admin dashboard & reports | Payment list, timeline, delivery log, resend, CSV | Adilbek |
| Stripe adapter | Checkout Session / PaymentIntent, refunds, status mapping | Adilbek |
| PayPal adapter | Orders v2 create/capture, refunds, status mapping | Nurbol |
| Mock provider | Deterministic scenarios and simulated webhooks | Nurbol |
| Webhook ingest | Signature verification, de-duplication, normalisation | Nurbol |
| Outbox dispatcher (worker) | HMAC signing, delivery, exponential back-off, delivery log | Nurbol |
| Reconciliation job | Polling fallback for stuck payments (Could) | Nurbol |

## 7.5 Supporting diagrams

**Payment state machine** — the only allowed status transitions (FR-11):

![Payment state machine](../diagrams/export/payment-state.png)

**Key scenario** — create payment, provider webhook, merchant notification:

![Sequence](../diagrams/export/sequence-create-payment.png)

**Data model (draft):**

![ER model](../diagrams/export/er-model.png)

**Domain / class diagram:**

![Domain classes](../diagrams/export/domain-class.png)

**Deployment (target):** three containers in `docker-compose.yml`. The file is not tested with all three
containers yet (DIP-21); the demonstration starts the same processes with `scripts/demo.py`.

![Deployment](../diagrams/export/deployment.png)

### Purpose, alternatives and implementation of each diagram

| Diagram | Question it answers | Main elements | Alternative considered | Implementation |
|---|---|---|---|---|
| System context | Who and what is outside the system? | 3 actors, 2 providers, merchant endpoint | Payer as a PayBridge user — rejected: card data would enter our scope | `api/openapi.yaml` |
| Use case | What can each actor do? | 12 use cases linked to FR IDs | User stories only — do not show shared steps (UC2, UC7) | Section 6 |
| Component | Which module does what, and who owns it? | API process, worker, 5 table groups | Microservices (ADR-001) | `src/paybridge/` |
| State | Which status changes are legal? | 7 statuses | Free status updates — a late webhook could overwrite a refund | `domain/state_machine.py` |
| Sequence | What happens between "pay" and "merchant is notified"? | API, DB, provider, worker, merchant | Calling the merchant inside the request (ADR-003) | `notifications/ingest.py`, `worker.py` |
| ER | What is stored, and which keys prevent duplicates? | 10 tables | Document store (ADR-002) | `notifications/schema.sql` (7 tables; `api_keys`, `refunds`, `audit_log` are not built yet) |
| Domain / class | How do code units depend on each other? | Payment, OutboxEvent, provider interface | Provider-specific payment classes — client code would depend on the provider | `domain/`, `providers/`, `notifications/` |
| Deployment | Where does each process run? | 3 containers | Kubernetes or cloud — not needed for a sandbox | `docker-compose.yml` |

## 7.6 Consistency check (requirements ↔ components ↔ data ↔ scenarios)

| Requirement | Use case | Component | Tables | Scenario / diagram |
|---|---|---|---|---|
| FR-01, FR-02 | UC10 | Auth & API keys | merchants, api_keys | — |
| FR-03, FR-07 | UC1 | Payments, adapters | payments | Sequence steps 1–8 |
| FR-08 | UC2 | Idempotency middleware | idempotency_keys | Sequence steps 2–3 |
| FR-09 | UC9 | Mock provider | payments, provider_events | — |
| FR-10, FR-11 | UC7 | Webhook ingest, Payments | provider_events, status_history | Sequence steps 9–12, state machine |
| FR-12, FR-13 | UC8 | Outbox dispatcher | outbox_events, delivery_attempts | Sequence steps 13–16 |
| FR-14 | UC5 | Refunds | refunds, payments | State machine |
| FR-05 | UC3 | Payments | payments | — |
| FR-06 | UC4 | Payments | payments, status_history | State machine |
| FR-15 | — | Payments | status_history, audit_log | — |
| FR-16, FR-17 | UC11, UC12 | Admin dashboard | all (read) | — |

## 7.7 Architecture decision records

| ADR | Decision |
|---|---|
| [ADR-001](adr/ADR-001-modular-monolith.md) | Modular monolith + worker instead of microservices |
| [ADR-002](adr/ADR-002-fastapi-postgresql.md) | Python/FastAPI and PostgreSQL |
| [ADR-003](adr/ADR-003-transactional-outbox.md) | Transactional outbox for outbound webhooks |
| [ADR-004](adr/ADR-004-row-lock-delivery.md) | Worker holds a row lock during delivery |
