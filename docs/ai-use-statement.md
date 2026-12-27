# AI Use Statement — PA1

**Project:** PayBridge (Capstone Project CP 2026)
**Team:** Adilbek Zhetpyspayev, Nurbol Amangeldinov (SE-2406)

| Tool | Purpose | Parts of the work where it was used |
|---|---|---|
| Claude (Anthropic) | Checking the submission against the PA1 requirements; drafting text of missing sections; language editing | Project proposal (target users, aim, objectives, MVP, success criteria), project charter, limitations column of the literature table, source references in the existing-system comparison |
| _add other tools if used_ | | |

AI was **not** used to generate sources, interview data or measurement results. All
references were verified by the team, and every AI-assisted text was reviewed and edited by
the responsible student. Key prompts are kept in `docs/ai-log.md`.

Signed: Adilbek Zhetpyspayev, Nurbol Amangeldinov — date: ________

---

# AI Use Statement — PA2

| Tool | Purpose | Parts of the work where it was used |
|---|---|---|
| Claude (Anthropic) | Writing code and tests | Proof of concept (`src/paybridge/notifications/`), fault-injection script, integration and signature tests, Docker files |
| Claude (Anthropic) | Drafting and checking documents | Traceability table, backlog order, standards check, ADR-004 and alternatives in ADR-001 … ADR-003, deployment and class diagrams, schedule, estimates, risk register, PA2 report |

Claude was also used in October 2026 for drafts of the documents, diagrams and prototype code of the first version
(tag `prob-period-1`). The PA1 statement above did not mention this; it is corrected here. No other AI tools were used.

The proof-of-concept results in Section 9.7 come from a real run of the script and can be repeated. No supervisor
comments, interviews or users were invented. Key prompts are in `docs/ai-log.md`.

---

# AI Use Statement — MTR

| Tool | Purpose | Parts of the work where it was used |
|---|---|---|
| Claude Opus 5.6 (Anthropic) | Writing code and tests | Core scenario: PostgreSQL storage, idempotency, merchants and API keys, webhook endpoint, demo shop and MockPay page, launcher, all new tests |
| Claude Opus 5.6 (Anthropic) | Calculations and text | Progress report, ADR-005, velocity, burndown chart, variance, revised plan and risk values |

No other AI tools were used. Task estimates, due dates and states come from our YouTrack board, commit dates from Git. Test
results come from real runs. Actual working hours were not logged, so no hours were invented. Files written with AI
have a comment `AI-assisted`. Key prompts are in `docs/ai-log.md`.
