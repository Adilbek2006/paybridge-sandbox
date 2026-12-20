# Project Charter — PayBridge

Capstone Project (CP 2026), 6B06102 Software Engineering. Prepared in Week 1; assessed as part of PA1.

| Item | Content |
|---|---|
| **Project** | PayBridge: REST API Service for Payment System Integration (Sandbox Environment) |
| **Team** | Adilbek Zhetpyspayev (SE-2406), Nurbol Amangeldinov (SE-2406) |
| **Supervisor** | Kamila Islyamovna Tanyrbergenova, Senior Lecturer |
| **Repository** | https://github.com/Adilbek2006/paybridge-sandbox |
| **Task board** | YouTrack project DIP, board "PayBridge" |

## 1. Problem

Each payment provider has its own API, idempotency mechanism, webhook signature scheme and
retry policy. Small teams re-implement and re-test the same reliability patterns for every
provider, and provider sandboxes do not reproduce production failures. Details: Section 1.3
and Section 2.

## 2. Stakeholders

| Stakeholder | Interest | Involvement |
|---|---|---|
| Merchant developers (small teams) | One API, built-in idempotency and reliable webhooks | Interviewees (Section 2.3), usability walkthrough (M6) |
| QA engineers | Deterministic failure scenarios | Interviewees, mock provider users |
| Merchant administrators / support | Visibility of payments and deliveries | Dashboard users |
| Supervisor | Feasible scope, engineering complexity, quality of evidence | Review meetings every two weeks (Section 11) |
| Instructor / committee | Assessment of PA1–PA4 and the defence | Receives submissions via Moodle |
| Payment providers (Stripe, PayPal) | — (external dependency) | Test-mode / sandbox APIs used |

## 3. Objectives

O1–O6, Section 1.6.

## 4. Scope

In scope / out of scope: Section 1.8. Summary: unified API, idempotency, Stripe + PayPal
sandbox + mock provider, verified inbound and signed outbound webhooks, dashboard; no real
money, no card data, no local PSPs.

## 5. Agreed MVP

Must requirements FR-01–FR-04, FR-07–FR-14, FR-18, NFR-07 (Section 1.9).

## 6. Success criteria

SC1–SC8, Section 1.10 (based on metrics M1–M8, Section 9.3).

## 7. Prior-work snapshot

| Kind of prior work | Examples | What PayBridge takes / changes | Details |
|---|---|---|---|
| Provider platforms | Stripe, PayPal | Reuse their idempotency and signature ideas; hide their differences behind one API | Section 4 |
| Payment orchestration / abstraction | Hyperswitch, Active Merchant, Spreedly | Too complex to self-host (Hyperswitch), library-only without webhooks (Active Merchant) or SaaS (Spreedly) → gap for a lightweight self-hosted sandbox | Section 4 |
| Research | REST design rules [S2, S3], idempotency [S11, G6], microservice data management [S7], monolith vs microservices [S8], API testing [S5] | Design-first contract, Idempotency-Key, outbox, modular monolith, mock provider | Section 3 |

## 8. Individual responsibilities

| Area | Responsible | Reviewer |
|---|---|---|
| Payment domain, state machine, idempotency, auth, data model | Adilbek | Nurbol |
| Stripe adapter, refunds | Adilbek | Nurbol |
| Admin dashboard, reports, CSV | Adilbek | Nurbol |
| PayPal adapter, mock provider | Nurbol | Adilbek |
| Inbound webhooks, outbox worker, retries | Nurbol | Adilbek |
| Docker, CI, load and fault-injection tests | Nurbol | Adilbek |
| Docs: Sections 1, 3, 6, 7, 10, 11 | Adilbek | Nurbol |
| Docs: Sections 2, 4, 5, 8, 9 | Nurbol | Adilbek |
| Supervisor communication, submissions | Adilbek | Nurbol |

## 9. Constraints and key risks

- Course budget: 150 hours per student; sandbox only.
- Main risks (full register in Section 10.5): user interviews delayed (R10), provider
  sandbox limitations, underestimated webhook/outbox complexity.
