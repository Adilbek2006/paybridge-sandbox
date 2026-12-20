# 3. Literature Review

## 3.1 Method

Sources searched in IEEE Xplore, ACM Digital Library, SpringerLink and Google Scholar.
Keywords: REST API design, idempotency, payment gateway, microservices vs monolith, API testing.
Criteria: relevant to project decisions, peer-reviewed or official standard, published 2021-2026
(except foundational works). Result: 13 scientific sources, 18 technical sources.

## 3.2 Theme A — REST API design

Fielding (2000) defines REST constraints: statelessness, uniform interface, resource identification.
Kotstein and Bogner (2021) surveyed 8 experts on 82 REST rules — 28 rated highly important
for usability and maintainability. Bogner et al. (2023) showed that violating these rules
reduces API understandability in a controlled experiment. Coblenz et al. (2023) found that
design-first OpenAPI specs reduce integration errors.

Impact on PayBridge: API contract written first in OpenAPI 3.1, plural noun resource names,
correct HTTP status codes, errors in RFC 9457 Problem Details format.

## 3.3 Theme B — Idempotency and reliability

Helland (2012) argues all distributed operations must be idempotent because retries are
unavoidable. IETF Idempotency-Key draft standardizes the header. Garcia-Molina and Salem (1987)
introduced sagas for long-lived transactions with compensating actions. Laigner et al. (2021)
found teams avoid distributed commits and use async events instead, causing inconsistency.

Impact on PayBridge: Idempotency-Key required on all state-changing endpoints, payment modelled
as a state machine, outbox pattern for reliable webhook delivery.

## 3.4 Theme C — Architecture style

Blinowski et al. (2022) compared monolith vs microservices — monolith performed better on
single machine, microservices not suitable for small systems. Laigner et al. (2021) add that
data management across services is the hardest microservices problem.

Impact on PayBridge: modular monolith + separate worker instead of microservices.
Keeps system manageable for a two-person team while maintaining clear module boundaries.

## 3.5 Theme D — API testing

Golmohammadi et al. (2023) surveyed 92 papers — external dependencies are the main testing
obstacle. Kim et al. (2022) compared 10 test tools on 20 services — coverage still limited.

Impact on PayBridge: providers isolated behind interfaces, replaced by deterministic mock
provider in tests. Hand-written acceptance tests derived from requirements.

## 3.6 Theme E — Payment APIs and security

OWASP API Security Top 10 (2023): broken auth, object-level auth, SSRF through callback URLs
are most relevant risks for PayBridge. PCI DSS v4.0 requires cardholder data protection —
avoided by using provider-hosted payment pages, PayBridge never receives card numbers.

## 3.7 Summary table

| # | Source | Key finding | Limitations | Use in PayBridge |
|---|---|---|---|---|
| S1 | Fielding (2000) | REST architectural constraints | Describes an architectural style, not concrete rules for JSON/HTTP APIs; no empirical evaluation | API design basis |
| S2 | Kotstein & Bogner (2021) | 28 REST rules highly important | Expert opinion (Delphi) from a small panel, not measured effect on real APIs | Naming and status codes |
| S3 | Bogner et al. (2023) | Rule violations reduce understandability | Controlled experiment on small API snippets with a limited set of rules; may not generalise to large APIs | OpenAPI review checklist |
| S4 | Coblenz et al. (2023) | Design-first specs reduce errors | Qualitative interview study with a small sample; no quantitative measurement | Design-first approach |
| S5 | Golmohammadi et al. (2023) | External deps hinder testing | Survey of research literature; most tools are research prototypes | Mock provider |
| S6 | Kim et al. (2022) | Tool coverage still limited | Evaluated on open-source services, not payment APIs; tools change quickly | Hand-written acceptance tests |
| S7 | Laigner et al. (2021) | Async events cause inconsistency | General microservice systems, not payment-specific; based on open-source repositories and a practitioner survey | Outbox pattern |
| S8 | Blinowski et al. (2022) | Monolith better for small systems | Results depend on the chosen benchmark application and deployment setup | Modular monolith |
| S9 | Daraghmi et al. (2022) | Enhanced saga higher throughput | Evaluated on a prototype, not in production payment systems | Compensation logic |
| S10 | Garcia-Molina & Salem (1987) | Saga pattern | Database context that predates web APIs; assumes compensations are always possible (a captured payment can only be refunded) | Payment workflow |
| S11 | Helland (2012) | Idempotence is a design requirement | Position paper without empirical data; gives principles, not an implementation | Idempotency-Key |
| S12 | Rastogi et al. (2023) | Open banking APIs support inclusion | Policy/economics study in India; only indirect relevance to the technical design | Relevance argument |
| S13 | Adireddy (2024) | Keys + reconciliation reduce duplicates | Practitioner paper without a rigorous evaluation; lower-ranked venue — used only as supporting evidence | Supporting evidence |

## 3.8 Limitations taken into account by PayBridge

- None of the sources evaluates a unified sandbox across several payment providers; the
  benefit of PayBridge is therefore measured directly against a direct-integration baseline
  (Section 9.5) instead of being assumed.
- Saga compensation [S10] cannot "undo" a captured payment, so PayBridge models refunds as
  new forward operations in the state machine instead of rollbacks.
- Performance results [S8] depend on the setup, so PayBridge fixes its own measurement
  conditions (Section 9.4) and does not rely on published numbers.
- Expert and qualitative findings [S2, S4] are not proven effects, so they guide API style
  but are not used as success criteria.
