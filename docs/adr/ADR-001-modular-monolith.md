# ADR-001: Modular monolith with a separate worker

- **Status:** Accepted (2026-10-20)
- **Context:** The original project application described a "microservice architecture".
  The system has one bounded context (payments), a two-person team, and sandbox-level load.
  Benchmarks show monoliths outperform microservices on a single machine and that
  microservices are not the best fit for small systems [S8]; distributed data management is a
  major source of complexity [S7].
- **Decision:** Build one deployable API application with strict internal modules
  (auth, payments, refunds, providers, webhooks, notifications, admin) and one separate worker
  process. Modules communicate through Python interfaces, not HTTP.
- **Consequences:** + local ACID transactions, simpler testing and deployment; + module
  boundaries allow extracting the notification worker or adapters into services later;
  – the API and worker scale together with the database.
- **Alternatives:**

| Option | Advantage | Why not chosen |
|---|---|---|
| Microservices (payments, webhooks, notifications) | Independent scaling and deployment | A status change and its notification would be in different databases, so NFR-02 needs a distributed transaction or saga [S7]; too much operation work for two people |
| One process without a worker | Simplest deployment | Slow merchant endpoints would block API requests (NFR-01); a restart would interrupt retries (NFR-04) |

- **Requirements that decided:** NFR-02, NFR-04, NFR-05.
