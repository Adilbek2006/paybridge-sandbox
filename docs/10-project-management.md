# 10. Project Management and Risks

## 10.1 Tools and links

| Item | Link |
|---|---|
| Git repository | `https://github.com/Adilbek2006/paybridge-sandbox` |
| Submitted version (probation period 1) | tag `prob-period-1` → `https://github.com/Adilbek2006/paybridge-sandbox/tree/prob-period-1` |
| YouTrack project | `https://paybridge-se2406.youtrack.cloud/projects/DIP` (agile board "PayBridge") |
| Backlog snapshot | `project/youtrack-tasks.csv` |
| Risk register | `project/risk-register.csv` |
| Git workflow rules | `project/git-workflow.md` |

## 10.2 Way of working

- **One YouTrack task per meaningful work item** (`DIP-<n>`), with assignee, priority,
  due date, expected outcome and acceptance criteria. Status flow:
  `Open → In Progress → Review → Done`; a task is moved to *Done* only when its acceptance
  criteria are met and its PR is merged.
- **Branches** `DIP-<n>-short-name`; **commits** `DIP-<n>: <imperative summary>`.
- **Every change goes through a Pull Request** to `main`; the PR references the task,
  explains the change *in the author's own words*, and states how it was checked.
  The other team member reviews every PR before merge.
- Each student commits only from **their own GitHub account** with their own name/e-mail.
- Weekly team sync (Monday, 30 min); supervisor meeting every two weeks (Section 11).
- Pre-defense versions are tagged (`prob-period-1`, `pre-defense-1`, `pre-defense-2`,
  `final-pre-defense`); tags are never moved.

## 10.3 Allocation of responsibilities

The allocation was revised compared with the initial project application ("Adilbek —
frontend and reports; Nurbol — backend and microservices"). In an API-centric project the
backend is the core, so both students now own a substantial and separately assessable part
of the backend, and documentation is split evenly. Planned effort is balanced
(remaining work: 83 h for Adilbek and 80 h for Nurbol).

| Area | Responsible (R) | Reviewer |
|---|---|---|
| Payment domain, state machine, idempotency, auth, data model | Adilbek | Nurbol |
| Stripe adapter, refunds | Adilbek | Nurbol |
| Admin dashboard, reports, CSV | Adilbek | Nurbol |
| PayPal adapter, mock provider | Nurbol | Adilbek |
| Inbound webhooks, outbox worker, retries | Nurbol | Adilbek |
| Docker, CI, load and fault-injection tests | Nurbol | Adilbek |
| Docs: Sections 1, 3, 6, 7, 10 | Adilbek | Nurbol |
| Docs: Sections 2, 4, 5, 8, 9 | Nurbol | Adilbek |
| Supervisor communication, Section 11, submissions | Adilbek (team representative) | Nurbol |

## 10.4 Schedule and milestones

**Change of plan.** The internal targets MS1 (21.11.2026) and MS2 (19.12.2026) were not met: tasks DIP-20 … DIP-30
are still open on 27.12.2026. The schedule below replaces them. It follows the 10-week course; week 3 began on
14.12.2026 according to Moodle.

| Course week | Dates | Result |
|---|---|---|
| 1–2 | 30.11 – 13.12 | Based on the analysis, design and prototype of October (tag `prob-period-1`) |
| 3 | 14.12 – 20.12 | PA1: charter, proposal, related work (tag `pa1`) |
| 4 | 21.12 – 27.12 | PA2: requirements, design, proof of concept, plan (tag `pa2`) |
| 5–10 | 28.12 – 07.02 | Sprints S1–S6 |

| Sprint | Course week | Dates | Goal | Adilbek | Nurbol | Hours A / N |
|---|---|---|---|---|---|---|
| S1 | 5 | 28.12 – 03.01 | Schema, CI, provider account spikes, async mock | DIP-18 (2), DIP-20 (6); introduction (4); chapter 1 (3) | DIP-19 (2), DIP-21 (3), DIP-24 (6); chapter 1 (3) | 15 / 14 |
| S2 | 6 | 04.01 – 10.01 | Auth, idempotency, webhook ingest and outbox on PostgreSQL | DIP-22 (8), DIP-23 (8) | DIP-25 (8), DIP-26 (6) | 16 / 14 |
| S3 | 7 | 11.01 – 17.01 | Stripe and PayPal adapters, refunds | DIP-27 (10), DIP-29 (6) | DIP-28 (12); chapter 1 (4) | 16 / 16 |
| S4 | 8 | 18.01 – 24.01 | Dashboard; load and fault-injection suite; **pre-defense on 23.01** | DIP-30 (12); draft of chapters 2-3 (4) | DIP-32 (10); slides (4); draft of chapters 2-3 (2) | 16 / 16 |
| S5 | 9 | 25.01 – 31.01 | Baseline comparison, security, usability | DIP-34 (6), DIP-35 (6) | DIP-33 (8), DIP-37 (4) | 12 / 12 |
| S6 | 10 | 01.02 – 07.02 | Final course report and demo | course report and demo (8) | course report and demo (8) | 8 / 8 |
| **Total** | | | | | | **83 / 80** |

Numbers in brackets are remaining hours. DIP-20, DIP-21, DIP-25 and DIP-26 were reduced by 2, 3, 2 and 6 h
because the proof of concept already contains a part of them.

**Capacity check.** 15 h per person per week × 2 people × 6 weeks = 180 h. Planned: 163 h. Reserve: 17 h (9%).
The plan includes 24 h of thesis writing and slides for the pre-defense on 23.01.2027. To make room for it, DIP-31 (5 h) and
DIP-36 (6 h) were moved after the course, before the final diploma version in April.

| Milestone | Date | Exit criterion |
|---|---|---|
| M-A Core on PostgreSQL | 10.01.2027 | FR-01 … FR-04, FR-08 … FR-13 pass on PostgreSQL in CI |
| M-B MVP | 17.01.2027 | The same client request works with Stripe, PayPal and mock; refunds work |
| **Pre-defense 1** | 23.01.2027 | Introduction, chapter 1, slides and a working prototype; draft of chapters 2 and 3 |
| M-C Evaluation | 31.01.2027 | M1 … M8 measured and compared with the baseline |
| M-D Course end | 07.02.2027 | Final report and demo |
| MS4 Diploma | 04.2027 | Explanatory note, final pre-defense (tag `final-pre-defense`) |

**Critical path:** DIP-20 → DIP-25 → DIP-28 → DIP-33 → DIP-34. A delay of any of these tasks moves the evaluation.

## 10.5 Risks

**Qualitative scale.** Probability: low < 20%, medium 20–39%, high ≥ 40%. Impact: low < 6 000 KZT, medium
< 12 000 KZT, high ≥ 12 000 KZT. Level = product of the two scores (1–3): high ≥ 6, medium ≥ 3.

**Quantitative scale.** Expected cost = probability × (hours × 1,240 KZT + cash). The hourly rate is
207 711 KZT per month (median salary expectation of IT specialists with less than one year of experience,
hh.kz, Q1 2026 [G19]) divided by 168 h and rounded. Nobody is paid: it is the value of our time.
Probabilities, hours and cash amounts are team estimates, not measurements.

| ID | Category | Risk | P | Impact | Expected cost, KZT | Level | Response | Owner |
|---|---|---|---|---|---|---|---|---|
| R1 | Technical | Stripe test account cannot be opened from Kazakhstan or is limited | 40% | 10 h | 4,960 | High | Reduce: spike DIP-18 in S1. Fallback: stripe-mock and Stripe CLI fixtures behind the same interface | Adilbek |
| R2 | Technical | PayPal sandbox is restricted by region | 40% | 8 h | 3,968 | High | Reduce: spike DIP-19 in S1. Fallback: another open sandbox provider | Nurbol |
| R3 | Technical | A provider changes its API or webhook format | 10% | 6 h | 744 | Low | Accept: pin API versions, contract tests per adapter | Both |
| R4 | Technical | Webhooks need a public HTTPS address during development | 50% | 3 h | 1,860 | Medium | Reduce: Stripe CLI forwarding, tunnel, mock provider in tests | Nurbol |
| R5 | People | Author cannot explain code written with AI assistance | 30% | 12 h | 4,464 | High | Reduce: PR explains the change in the author's words; weekly "explain your PR" session | Both |
| R6 | People | One member is unavailable (illness, exams) | 30% | 15 h | 5,580 | High | Reduce: weekly sync; move tasks when a due date slips by more than 3 days | Adilbek |
| R7 | Scope | Scope grows (new providers, subscriptions) | 30% | 8 h | 2,976 | Medium | Avoid: MoSCoW; Kazakhstani PSP is Won't in this release | Adilbek |
| R8 | Organisational | Committee cannot open the repository or the board | 10% | 2 h | 248 | Low | Reduce: check access from a private browser window before each submission | Adilbek |
| R9 | Security | API keys are committed to Git | 10% | 4 h | 496 | Low | Avoid: .env ignored, placeholders only; add secret scanning in DIP-35; rotate a leaked key | Nurbol |
| R10 | Evidence | User needs stay unconfirmed: no interviews were conducted | 50% | 6 h | 3,720 | High | Reduce: usability walkthrough (DIP-37) and measured baseline comparison (DIP-34) | Nurbol |
| R11 | Technical | Merchant notifications are lost when the worker or receiver fails | 10% | 12 h | 1,488 | Medium | Reduced by the proof of concept (probability was 40%); regression test in the suite | Nurbol |
| R12 | Schedule | The plan slips again: internal targets MS1 and MS2 were missed | 50% | 12 h | 7,440 | High | Reduce: weekly gate; DIP-31 and DIP-36 are already moved out of the course; the next cut is the resend and filter functions of DIP-30 | Both |
| R13 | Financial | Paid hosting or tunnel is needed for a public demo | 30% | 15 000 KZT | 4,500 | High | Avoid: demo on a laptop with docker compose; pay only if the committee asks for a public URL | Nurbol |
| R14 | Financial | A live key is used by mistake and real money is charged | 5% | 20 000 KZT | 1,000 | Medium | Avoid: accept only test-mode keys (sk_test_…) at start-up; refund at once | Adilbek |
| R15 | Financial | A laptop fails and must be repaired | 10% | 40 000 KZT | 4,000 | Medium | Reduce: push work daily; run on the second laptop | Both |

**Total expected cost: 47,444 KZT**, of which 30.6 h of work and 9,500 KZT in cash. The plan keeps a reserve
of 17 h (Section 10.4). This is less than the expected loss of time, so the plan is tight. If the reserve is used up, the
resend and filter functions of the dashboard (DIP-30) are cut first; Must requirements stay.

## 10.6 Dependencies

| Type | Dependency | Needed by |
|---|---|---|
| External | Stripe account (test mode), Stripe CLI | DIP-27 |
| External | PayPal developer account with sandbox business/personal accounts | DIP-28 |
| External | GitHub (repo, Actions), YouTrack instance | all |
| External | 3–5 participants of the usability walkthrough | DIP-37 |
| External | Supervisor availability for reviews | DIP-15 and each milestone |
| Internal | DIP-20 (schema) → DIP-22, DIP-23; DIP-25 (ingest) → DIP-26 (outbox), DIP-28 (PayPal); DIP-26 → DIP-30 (dashboard deliveries); DIP-28 → DIP-33 (baseline client) → DIP-34 (comparison) | see `project/youtrack-tasks.csv` |

## 10.7 Status on 27.12.2026

**Completed:** analysis and design documents (Sections 1–12), 8 diagrams, 4 ADRs, OpenAPI contract, API prototype,
proof of concept of webhook processing and notification delivery on PostgreSQL, 146 passing test cases,
Docker files.

**Known limitations:** the REST API still uses in-memory storage; Stripe and PayPal are not connected; there is
no CI pipeline yet (DIP-21); no user interviews were conducted, so A1–A4 remain assumptions.

**Next steps:** sprint S1 (DIP-18, DIP-19, DIP-20, DIP-21, DIP-24).
