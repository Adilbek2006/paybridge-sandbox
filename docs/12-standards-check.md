# 12. Standards and Legal Applicability Check

Only the parts that help this project are used. The team worked with the public abstracts and tables of
contents of the standards and with secondary literature, not with the full paid texts, so **no conformity is claimed**.

## 12.1 ISO/IEC/IEEE 29148:2018 — requirements [G20]

| Guidance | Applied to | Result |
|---|---|---|
| Unique identification and priority | All requirements | FR-01 … FR-20, NFR-01 … NFR-08, MoSCoW |
| Verifiable (5.2.5) | All Must requirements | Each has a measurable criterion and a test or planned test (Section 6.5) |
| Unambiguous (5.2.5) | FR-13 | **Defect found and fixed:** "up to 8 attempts" did not match the 8 pauses in ADR-003 (9 attempts) |
| Singular (5.2.5) | FR-08, FR-12, NFR-03 | **Deviation accepted:** each combines several rules. The IDs are already used in code and on the board, so the rules are tested one by one instead of being renumbered |
| Correct (5.2.5) | FR-01, FR-07, FR-09 | **Open:** they rely on assumptions A1–A4, which no user has confirmed |
| Traceable | All | Requirement → evidence → task → test (Section 6.5) |
| Separate documents for business, stakeholder and system requirements | — | Not applied: one software system and two developers; the SRS is enough |

## 12.2 ISO/IEC/IEEE 42010:2022 — architecture description [G21]

| Clause | How it is addressed |
|---|---|
| 6.2 Stakeholders | Merchant developer, QA engineer, administrator, supervisor and committee, the team |
| 6.4 Concerns | Reliability (NFR-02, NFR-04), security (NFR-03), changeability (NFR-05), ease of integration (NFR-06), feasibility |
| 6.6, 6.7 Viewpoints and views | Table below |
| 6.9 Correspondences | Requirement ↔ use case ↔ component ↔ table (Section 7.6) |
| 6.10 Decisions and rationale | ADR-001 … ADR-004 |

| View | Diagrams | Stakeholders | Concern |
|---|---|---|---|
| Context | System context, use case | Merchant developer, committee | What the system does and where it ends |
| Structure | Component, domain / class | Team | Changeability, work split |
| Behaviour | State, sequence | Team, QA engineer | Reliability, legal status changes |
| Information | ER model | Team | No duplicates, no lost events |
| Deployment | Deployment | Administrator, committee | How to run it |

Not applied: a formal architecture description language and a documented framework, because no tool or
stakeholder needs them.

## 12.3 National requirements of the Republic of Kazakhstan

This is the team's own preliminary reading, not legal advice. **It has not been confirmed by the supervisor yet**; the
question is on the agenda in Section 11.3.

| Act | Relevant part | Applies? | Consequence for PayBridge |
|---|---|---|---|
| Law No. 11-VI of 26.07.2016 "On Payments and Payment Systems" [G22] | Article 12: types of payment services; item 2(5) excludes technological support of payment services | Not in the sandbox: no real money is moved | Live mode stays out of scope. Before real use, the operator must check whether the service is only technological support |
| Law No. 94-V of 21.05.2013 "On Personal Data and their Protection" [G23] | Article 12: storage; Article 22: duties of the owner and operator | Limited: the sandbox uses invented customers, but `metadata` is a free field | The API guide forbids personal data in `metadata`; no names, e-mails or card data are stored; real use needs a separate check |
