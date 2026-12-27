# 11. Supervisor Feedback

**Supervisor:** Kamila Islyamovna Tanyrbergenova, Senior Lecturer.
Feedback is collected at review meetings and in GitHub PR comments. Each comment is recorded
with the team's decision and a link to the resulting change.

## 11.1 Review meetings

| # | Date | Format | Deliverables reviewed | Participants |
|---|---|---|---|---|
| 1 | 21.10.2026, 10:00 | In person, room 1.3.251 | Materials for the first submission: proposal and scope, role allocation, requirements, architecture and ADRs, API contract, prototype, YouTrack board; answers for the submission form | Supervisor, Adilbek, Nurbol |

## 11.2 Feedback log and decisions

| # | Deliverable | Supervisor's comment | Decision | Resulting change | YouTrack |
|---|---|---|---|---|---|
| 1 | Materials for the first submission (meeting 1) | "All points accepted. At this moment all done properly." | Accepted. The team continues with the plan in Section 10; the next review is at Milestone 1 (21.11.2026). | None required | DIP-15 |
| 2 | Thesis and preparation for the first pre-defense (23.01.2027) | Thesis: introduction, 3 chapters (theory, work process, results), conclusion; 3–7 clear tasks; every technology choice is justified. All AI use must be declared, and AI-generated code must be marked in comments. (Notes of the team, not a quotation) | Accepted | Comments `AI-assisted` in the source files; `docs/ai-log.md` completed; pre-defense added to the plan (Section 10.4) | DIP-15 |

Further comments from the next review meetings and from PR reviews will be added to this
table.

## 11.3 Topics for the next review

1. Is the scope (Stripe + PayPal sandbox + mock provider, no live payments) sufficient in
   engineering complexity for a two-person diploma project?
2. Is the revised allocation of responsibilities (Section 10.3) acceptable, given that it
   differs from the initial project application?
3. Is replacing "microservice architecture" with a modular monolith + worker (ADR-001)
   acceptable, given the evidence in [S7, S8]?
4. Are the evaluation metrics and the direct-integration baseline (Section 9) convincing?
5. Should a Kazakhstani payment provider be added as a stretch goal?
6. Progress of the user interviews (Section 2.3).
7. Confirmation of the national legal requirements (Section 12.3).
8. The new schedule: internal targets MS1 and MS2 were missed (Section 10.4).
9. Thesis: one text for both students or two, language, length, limits for similarity and AI text, date of the review.
