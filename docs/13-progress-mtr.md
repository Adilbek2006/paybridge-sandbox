# 13. Progress Report — Midterm Review (27.12.2026)

## 13.1 Core scenario

A customer buys headphones in a demo shop, pays on the page of the mock provider "MockPay", and the shop learns
the result through PayBridge.

1. The shop calls `POST /v1/payments` with an `Idempotency-Key`. PayBridge returns `requires_action` and a checkout address.
2. The customer pays. MockPay sends signed webhooks to `POST /webhooks/mock`.
3. PayBridge checks the signature. In one transaction it saves the event ID, the new status, the history row and the notification.
4. The worker sends a signed notification to the shop and repeats it when the shop does not answer.
5. The shop checks the signature and marks the order as paid.

| Difficult case | What the demonstration shows |
|---|---|
| The shop sends the same request again | The same payment is returned; the number of payments does not change |
| The provider sends the webhook three times | Answers: `applied`, `duplicate`, `duplicate` |
| Somebody sends a forged webhook | `400 Invalid signature`; the payment does not change |
| The shop is off when the customer pays | Attempts end with `503`; after the shop is on again: `200`, the order is paid |

![Demo shop](evidence/demo-shop.png)

## 13.2 How to run it

Python 3.12 or newer is enough. Docker is not needed: PostgreSQL 16 is installed as a Python package.

```bash
pip install -e ".[demo]"
python scripts/demo.py            # opens the demo shop in the browser
python scripts/demo.py --check    # the same scenario as an automatic test
```

On Windows double-click `demo.bat`. In the demonstration the pauses between attempts are ten times shorter (3 s
instead of 30 s for the first one).

## 13.3 Initial test results

`pytest` starts its own PostgreSQL. Results of 27.12.2026:

| Check | Result |
|---|---|
| Test cases | 161 passed, 0 failed (146 at PA2); 100 of them are tampered signatures (M4) |
| Line coverage | 96% |
| M2: 1 000 requests, 100 different keys, 10 parallel clients | 100 payments, 0 duplicates |
| M3 (preliminary): 1 000 notifications, 30% injected failures, worker killed twice | 0 lost, 2 delivered twice, 1 391 requests |
| Demonstration on Linux (Python 3.13), `--check` | 7 of 7 steps passed |
| Demonstration on Windows 11 (Python 3.14), by hand | payment, forged webhook, triple webhook and shop outage worked |

Not measured yet: response time under load (NFR-01). `docker compose` with three containers is not checked. There is
no CI (DIP-21), so tests are run by hand.

## 13.4 Progress against the plan

Baseline: 37 YouTrack tasks with the estimates and due dates of October, 227 h in total. A task counts only when it is
done; tasks in progress count as zero.

| Measure on 27.12.2026 | Hours | KZT (1,240 per hour) |
|---|---|---|
| Planned value (tasks due by today) | 187 | 231,880 |
| Earned value (tasks done) | 110 (48% of the project) | 136,400 |
| **Schedule variance** = earned – planned | **–77** | **–95,480** |
| Schedule performance index = earned / planned | 0.59 | |
| **Cost variance** = earned – actual cost | cannot be calculated | |

**Cost.** We did not log actual hours, so an honest cost variance does not exist. We do not replace it with a guess.
Hours are logged in YouTrack from 28.12.2026 (risk R17). The project uses free services only (GitHub, YouTrack, local
PostgreSQL), and no cash was planned for this period.

**Velocity** (estimated hours of tasks finished in a week):

| Week | Tasks | Velocity |
|---|---|---|
| 19–25.10 | 13 tasks: DIP-1 … DIP-3, DIP-5 … DIP-14 | 66 |
| 26.10 – 20.12 (8 weeks) | none | 0 |
| 21–27.12 | DIP-22 … DIP-26 | 44 |
| **Average of 10 weeks** | | **11** |

The last number is high because the code was written with an AI assistant. It is not a forecast for the next weeks:
provider accounts, writing and measurements cannot be accelerated in the same way.

![Burndown chart](evidence/burndown-mtr.png)

The revised plan ends at 25 h, not at zero: DIP-31 and DIP-36 (11 h) are moved after the course, and four October
tasks (DIP-4, DIP-15 … DIP-17, 14 h) are still open on the board.

**Forecast.** 118 h remain (78 h of tasks and 40 h of thesis writing) for six weeks, so we need about 20 h per week
from two people. The capacity is 30 h per week, but the average speed so far was 11 h. The plan works only if we work
every week.

## 13.5 Revised scope

| Change | Reason |
|---|---|
| DIP-22 … DIP-26 finished before S1–S2 | The core scenario was needed for this review |
| DIP-27 and DIP-28 (Stripe, PayPal) moved from S3 to S2 | Uncertain provider accounts are the largest technical risk (R1, R2) |
| DIP-31 (CSV) and DIP-36 (reconciliation) stay after the course | Should and Could priority; time is given to the pre-defense on 23.01.2027 |
| Interviews (DIP-4) not planned | Not conducted; user needs are checked in the walkthrough DIP-37 |
| Demonstration without Docker added | Docker Desktop does not start on one laptop (R16) |

The new schedule is in Section 10.4, the risks are in Section 10.5.

## 13.6 Repository and task board

- `main` contains all code and documents. Changes come through Pull Requests, one review per PR.
- YouTrack on 27.12.2026: 18 tasks done, 6 in progress (DIP-4, DIP-15, DIP-20, DIP-21, DIP-29, DIP-32), 13 open.
- Still missing in unfinished tasks: DIP-20 – Alembic migrations; DIP-21 – CI and a check of the containers;
  DIP-29 – refunds at real providers; DIP-32 – load test.

## 13.7 Contributions and technical decisions

| Student | Responsible for (code to explain) | Decisions to explain |
|---|---|---|
| Adilbek Zhetpyspayev | `services/payments.py`, `services/idempotency.py`, `services/merchants.py`, `services/transitions.py`, `domain/`, `api/deps.py`, `db.py` | One transaction for the key and the payment (ADR-005); one function for every status change; only the hash of an API key is stored |
| Nurbol Amangeldinov | `api/webhooks.py`, `notifications/`, `providers/mock.py`, `demo/`, `scripts/` | Signature is checked before parsing; outbox instead of a direct call (ADR-003); row lock during delivery (ADR-004); PostgreSQL without Docker |

The table shows responsibility, not typing. The new code was written with Claude (see `docs/ai-use-statement.md`) and
committed from Nurbol's account; Adilbek reviews it in the Pull Request.

## 13.8 Known limitations

- Only the mock provider is connected. Stripe and PayPal are the next step.
- The schema is created at start; there are no migrations (DIP-20).
- The signing secret of a merchant is stored in clear text, and the worker does not reject private IP addresses (DIP-35).
- One merchant has one API key and one webhook address. Key rotation is not implemented.
- Old idempotency keys are not deleted. Filters and cursor of the payment list (FR-05) are missing.
