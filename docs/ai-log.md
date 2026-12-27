# AI Use Log

Key prompts and how the results were used. The last column shows who reviewed
the result. Source files written with AI have a comment `AI-assisted` with the model and the date.

| Date | Student | Tool | Purpose | Key prompt (short) | What was used / changed | Checked by |
|---|---|---|---|---|---|---|
| 20.12.2026 | Adilbek | Claude (Anthropic) | Check PA1 deliverables against the assignment | "What does PA1 require? Here is our repo — what is missing?" | Gap list for PA1 (interviews, proposal fields, MVP, success criteria, charter, AI statement, tag) | Adilbek |
| 20.12.2026 | Adilbek | Claude (Anthropic) | Draft missing PA1 sections | "Let's do the missing parts" | Draft of Sections 1.2, 1.4–1.6, 1.8–1.10, 1.12 in `01-proposal.md`; `00-charter.md`; Limitations column and 3.8 in `03-literature-review.md`; Sources row in `04-existing-systems.md`. Content was taken from existing Sections 6, 9, 10 and reviewed | Adilbek, Nurbol |
| 20.12.2026 | Adilbek | Claude (Anthropic) | Update relevance evidence for PA1 | "Finish PA1 without interviews" | Rewrote Section 2.3 to state that interviews were not conducted and A1–A4 remain assumptions | Adilbek |
| 27.12.2026 | Nurbol | Claude (Anthropic) | Prepare PA2 | "Let's do this assignment too, everything according to the requirements" | Code and tests of the proof of concept (`src/paybridge/notifications/`, `scripts/`, `tests/integration/`, `tests/unit/test_signing.py`); Dockerfile, `docker-compose.yml`; deployment and class diagrams; ADR-004 and the alternatives in ADR-001 … ADR-003; Sections 6.5, 6.6, 8.8, 9.7, 10.4, 10.5, 12; first estimates of remaining hours and risk values; text of the PA2 report | Adilbek, Nurbol (read the report) |
| 27.12.2026 | Nurbol | Claude Opus 5.6 (Anthropic) | Prepare the midterm review | "There is one more deadline in 6 hours, let's do it just as carefully"; "Docker still hangs" | Core scenario on PostgreSQL (`src/paybridge/`), demo shop and launcher (`demo/`, `scripts/demo.py`, `demo.bat`), new tests, ADR-005, Section 13, changes in Sections 6–10, risk register, burndown chart, MTR report. Task data were taken from YouTrack | Review in the Pull Request |
| October 2026 | Adilbek, Nurbol | Claude (Anthropic); the exact model was not recorded | Help with almost all parts of the project | Prompts were not saved | Drafts of the documents, diagrams and prototype code. The students checked the documents and changed them; some of the GitHub work and the YouTrack board were done without AI | Adilbek, Nurbol (documents) |

Rules followed:
- AI was not used to invent sources, data or interview results. All references were checked
  to have a working DOI/URL.
- Interview records in `docs/evidence/` are written from real conversations only.
