# 1. Project Proposal

## 1.1 Project title

PayBridge: REST API Service for Payment System Integration (Sandbox Environment)

## 1.2 Team and supervisor

| Name | Group | Responsibilities (details in Section 10.3) |
|---|---|---|
| Adilbek Zhetpyspayev | SE-2406 | Payment domain, state machine, idempotency, auth, data model, Stripe adapter, refunds, admin dashboard; docs Sections 1, 3, 6, 7, 10, 11 |
| Nurbol Amangeldinov | SE-2406 | PayPal adapter, mock provider, inbound webhooks, outbox worker and retries, Docker, CI, load and fault-injection tests; docs Sections 2, 4, 5, 8, 9 |

**Supervisor:** Kamila Islyamovna Tanyrbergenova, Senior Lecturer.

## 1.3 Problem statement

Integrating payment providers (Stripe, PayPal, local PSPs) into a web application
requires dealing with different APIs, authentication flows, webhook formats and
retry logic for each provider separately. The providers differ in every
reliability-related mechanism — idempotent retries, webhook signatures and webhook
delivery windows (finding F1, Section 2) — and provider sandboxes do not reproduce
production failure behaviour (finding F2). Small development teams therefore
re-implement and re-test the same patterns — idempotency, signature verification,
delivery retries, de-duplication — for every provider and every project. Mistakes
in these patterns lead to duplicate charges and wrong order statuses.

## 1.4 Target users

| User group | Need |
|---|---|
| **Merchant developers** in small teams (backend / full-stack developers of online shops, SaaS products, startups) | Integrate one API instead of several; get idempotency and signed, retried webhooks without implementing them per provider |
| **QA engineers** who test payment flows | Reproduce declines, timeouts, delayed confirmations and duplicate webhooks deterministically, without depending on provider sandboxes |
| **Administrators / support staff** of the merchant | See payments, their status history and webhook deliveries in one place; resend a failed notification |

Students and instructors of backend courses are a secondary group (a safe sandbox for
learning payment integration patterns).

## 1.5 Aim

To develop a self-hosted sandbox service that gives developers a single, reliable REST API
for Stripe, PayPal and a deterministic mock provider, and to show by measurement that it
reduces client integration effort and prevents duplicate payments and lost notifications
compared with direct integration.

## 1.6 Objectives

| # | Objective | Measured by (Section 9.3) |
|---|---|---|
| O1 | Design and document a unified payment API as an OpenAPI 3.1 contract (payments, refunds, cancellations, webhooks) | Contract published; all Must endpoints implemented and covered by acceptance tests (M1) |
| O2 | Implement idempotent payment processing with a unified state machine | 0 duplicate payments in the idempotency stress test of 100 keys × 10 concurrent retries (M2) |
| O3 | Integrate Stripe (test mode), PayPal (sandbox) and a deterministic mock provider with 5 scenarios behind one provider interface | The same client request works with all three providers; all mock scenarios pass (FR-07, FR-09) |
| O4 | Implement verified inbound webhooks and reliable outbound notifications (HMAC-SHA256, transactional outbox, exponential back-off) | 0 forged webhooks accepted out of 100 (M4); 0 lost events in the fault-injection test (M3) |
| O5 | Evaluate PayBridge against the direct-integration baseline | ≥ 40% less client code / integration concepts (M5); p95 ≤ 300 ms at 50 req/s (M7) |
| O6 | Deliver the system so that a new developer can use it quickly | `docker compose up` on Windows/macOS/Linux; first sandbox payment ≤ 15 min (M6) |

## 1.7 Proposed solution

A self-hosted sandbox service with a single REST API that abstracts provider
differences. Developers test their integration once against PayBridge and switch
providers by changing one configuration value. The sandbox includes a deterministic
mock provider for automated testing without network calls. The architecture is a modular
monolith with a separate worker (ADR-001), FastAPI + PostgreSQL (ADR-002) and a
transactional outbox for notifications (ADR-003).

## 1.8 Scope

**In scope:**

- Unified REST API for initiating payments, refunds and cancellations
- Idempotency-Key support on all state-changing endpoints
- Unified payment state machine and audit log
- Inbound Stripe and PayPal webhooks with signature verification and de-duplication
- Outbound webhook delivery with HMAC-SHA256 signatures and automatic retries
- Adapters for Stripe (test mode) and PayPal (sandbox)
- Deterministic mock provider for automated tests
- Admin dashboard for transaction monitoring
- OpenAPI 3.1 specification
- Docker Compose deployment, CI, load and fault-injection tests

**Out of scope:**

- Production deployment and real money processing
- Card data storage (PCI DSS scope is avoided by using provider-hosted pages)
- Kazakhstani local PSP adapters (future work, FR-20)
- Subscriptions, recurring billing, payouts, multi-currency conversion
- Fraud detection and KYC
- High availability / multi-node deployment

## 1.9 Agreed MVP

The MVP is the set of **Must** requirements in Section 6:

1. Merchant creation with a hashed test API key; authenticated `/v1` endpoints (FR-01, FR-02)
2. Create and retrieve payments; provider selected per request (FR-03, FR-04, FR-07)
3. Idempotency-Key on all `POST` endpoints (FR-08)
4. Mock provider with 5 deterministic scenarios (FR-09)
5. Stripe test-mode and PayPal sandbox adapters with verified inbound webhooks and status
   mapping (FR-10, FR-11)
6. Signed outbound notifications with retries via the outbox worker (FR-12, FR-13)
7. Full and partial refunds (FR-14)
8. Health and readiness endpoints, `docker compose up` (FR-18, NFR-07)

Should requirements (list/filter, cancel, audit log, dashboard, CSV export) are delivered if
time allows; Could (reconciliation job) and Won't (Kazakhstani PSP) are not part of the MVP.

## 1.10 Success criteria

The project is successful if, at the end of the course, all of the following are
demonstrated (measurement conditions in Section 9.4):

| # | Criterion | Target | How verified |
|---|---|---|---|
| SC1 | Must requirements implemented | 100% of Must acceptance tests pass | CI report (M1) |
| SC2 | No duplicate payments under concurrent retries | 0 duplicates (100 keys × 10 retries) | Stress test, DB count (M2) |
| SC3 | No lost notifications under failures | 0 lost of 1 000 events; ≥ 99% delivered ≤ 5 min after receiver recovers | Fault-injection test (M3) |
| SC4 | Forged webhooks rejected | 0 of 100 accepted | Security test suite (M4) |
| SC5 | Lower integration effort than direct integration | ≥ 40% less client code / concepts | Baseline vs PayBridge client, `cloc` (M5) |
| SC6 | Performance | p95 `POST /v1/payments` ≤ 300 ms at 50 req/s, < 1% errors | Locust report (M7) |
| SC7 | Code quality | ≥ 70% line coverage of domain and provider modules | pytest-cov in CI (M8) |
| SC8 | Ease of use | Median ≤ 15 min to the first sandbox payment | Walkthrough with 3–5 participants (M6) |

## 1.11 Expected outcomes

1. A running FastAPI service with passing automated tests, started with `docker compose up`
2. OpenAPI 3.1 specification covering all endpoints
3. Verified integration with Stripe test mode and PayPal sandbox
4. Two reference client applications (baseline and PayBridge) and an evaluation report
   with metrics M1–M8
5. Load and fault-injection test results
6. Project documentation and the final explanatory note

## 1.12 Engineering complexity

The project is not a CRUD application: it requires concurrency-safe idempotency,
a state machine that must stay consistent under out-of-order and duplicate provider events,
cryptographic webhook verification for two different schemes, reliable asynchronous delivery
with the transactional outbox, and a measured comparison with a baseline.
