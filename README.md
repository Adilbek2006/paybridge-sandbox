# PayBridge

Diploma project — REST API service for payment system integration (sandbox environment).

## About

PayBridge provides a unified REST API to work with multiple payment providers (Stripe, PayPal).
Today the mock provider works; Stripe and PayPal are the next step.
The goal is to simplify payment integration for developers by handling idempotency,
webhook delivery and provider differences in one place.

This is a sandbox — no real money is involved.

## Team

| Name | Group | Role |
|---|---|---|
| Adilbek Zhetpyspayev | SE-2406 | Payment core, API, database, Stripe |
| Nurbol Amangeldinov | SE-2406 | PayPal, webhooks, Docker, CI, load tests |

Supervisor: Kamila Islyamovna Tanyrbergenova, Senior Lecturer

## Tech stack

- Python 3.12 + FastAPI
- PostgreSQL 16
- psycopg 3 with plain SQL; Alembic migrations are planned
- Docker Compose (optional)
- GitHub Actions (CI) is planned

## Documentation

All sections are listed in [docs/00-index.md](docs/00-index.md): charter, proposal, relevance
evidence, literature review, existing systems, technology comparison, requirements,
architecture, verification plan, project plan and risks, standards check. AI use is disclosed in [docs/ai-use-statement.md](docs/ai-use-statement.md).

## Project management

Tasks tracked in YouTrack (project DIP).
Git workflow rules: see project/git-workflow.md

## Quick start: the demonstration

Python 3.12 or newer. Docker is not needed.

```bash
python -m venv .venv
.venv\Scripts\activate           # Linux, macOS: source .venv/bin/activate
pip install -e ".[demo]"
python scripts/demo.py            # demo shop: http://127.0.0.1:9000, API docs: http://127.0.0.1:8000/docs
python scripts/demo.py --check    # the same scenario without a browser
```

On Windows you can double-click `demo.bat`. The scenario is described in [docs/13-progress-mtr.md](docs/13-progress-mtr.md).

## Tests

```bash
pip install -e ".[dev]"
pytest                            # starts its own PostgreSQL
```

## With Docker

```bash
docker compose run --rm poc       # 1000 notifications, 30% failures, worker killed twice
docker compose down               # remove the test database before the next run
docker compose up api worker      # API and worker
```
