# 2. Evidence of Relevance

The requirements of PayBridge are based on three kinds of evidence. Each finding below is
marked as **Verified** (supported by a cited source or by recorded interviews) or
**Assumption** (a hypothesis that the interviews or the evaluation must confirm or reject).

## 2.1 Analysis of available data: provider documentation

The team compared the official developer documentation of the two providers that will be
integrated. The differences below are what a client developer must handle separately when
integrating each provider directly.

| Aspect | Stripe (test mode) | PayPal (sandbox) | Consequence for a client developer |
|---|---|---|---|
| Idempotent retries | `Idempotency-Key` header on POST requests; keys up to 255 characters; keys may be pruned after at least 24 hours; reusing a key with different parameters returns an error [G1] | `PayPal-Request-Id` header; retention period varies by API and must be checked per endpoint [G4] | Two different retry mechanisms and lifetimes to understand and implement |
| Webhook authenticity | HMAC-SHA256 signature in the `Stripe-Signature` header with a timestamp; libraries use a default 5-minute tolerance to prevent replay attacks; raw body required [G2] | Either CRC32-based signature verification with a certificate, or a call to PayPal's verify-signature endpoint [G3] | Two different cryptographic verification procedures |
| Webhook retries | Up to three days with exponential back-off in live mode; in a sandbox only three retries over a few hours [G2] | Up to 25 attempts over 3 days, then the event is marked "Failed" [G3] | Different failure windows; sandbox behaviour differs from production |
| Ordering / duplicates | Delivery order is not guaranteed; the same event can be delivered more than once; event IDs must be tracked [G2] | Retries imply that duplicates are possible [G3] | The client must de-duplicate and must not rely on order |

**Finding F1 (Verified):** two widely used providers differ in every reliability-related
mechanism (retries, signatures, delivery windows). A developer who integrates both must
implement and test these mechanisms twice.

**Finding F2 (Verified):** Stripe's sandbox retries webhooks only three times over a few
hours, whereas live mode retries for three days [G2]. Sandbox testing therefore does not
reproduce production failure behaviour, which supports the need for a controllable mock
provider.

**Finding F3 (Verified):** card payments in Kazakhstan are now mostly cashless (cash
withdrawals ≈12.9% of card turnover in 2025, versus more than 50% in 2019) [G12], so
the number of businesses that must accept online payments is growing.

## 2.2 Analysis of the literature

- Practitioners avoid distributed transactions between services and instead coordinate state
  with asynchronous events written by application code, which is error-prone [S7].
- Idempotency must be designed explicitly into any system where messages can be retried [S11].
- Missing or outdated API specifications are a recurring problem for API consumers; a
  design-first OpenAPI contract helps [S4].

## 2.3 Discussions with potential users (interviews)

**Status for PA1: interviews have not been conducted.** At this stage the relevance of the
project rests on two kinds of evidence that are fully documented and checkable: analysis of
the official provider documentation (Section 2.1, findings F1, F2) and public data and
literature (Sections 2.1–2.2, findings F3, F4). No interview data is reported in this
submission, and no requirement is justified by interview results.

Because no user has confirmed them yet, the user-facing statements A1–A4 remain
**assumptions** (Section 2.4). This is a known limitation of the current evidence and is
recorded as risk R10 in Section 10.5.

**Planned validation.** The interview guide and the record template are ready in
`docs/evidence/interview-guide.md`. The planned participants are:

| # | Role (target user group) | Organisation type |
|---|---|---|
| I1 | Backend developer who has integrated a payment provider | E-commerce / fintech company |
| I2 | Backend or full-stack developer | Small SaaS / startup |
| I3 | QA engineer who tests payment flows | IT company |
| I4 | Owner or IT person of a small online shop | Small business |

If interviews are conducted later, each will be recorded as a separate anonymised file
`docs/evidence/interview-I<n>.md` together with a table showing whether each hypothesis
H1–H5 was confirmed, rejected or remained unclear. Independently of the interviews, the
usability walkthrough with 3–5 participants (metric M6, Section 9.3) and the comparison with
the direct-integration baseline (metric M5, Section 9.5) will provide user-based and measured
evidence at the evaluation stage.

Hypotheses to be tested:

| Hypothesis | Related assumption |
|---|---|
| H1. Integrating a second provider takes as much effort as the first | A1 |
| H2. Duplicate charges / duplicate orders on retry have happened or are a real concern | A2 |
| H3. Missed or delayed webhooks have caused incorrect order statuses | A3 |
| H4. Reproducing declines / timeouts in provider sandboxes is difficult | A4 |
| H5. A single dashboard of transactions and webhook deliveries would be useful | — |

Section 2.5 shows which evidence each requirement relies on: the core reliability
requirements FR-08…FR-13 are supported by verified findings F1, F2 and F4 and therefore do
not depend on interview results.

## 2.4 Verified findings vs. assumptions

| ID | Statement | Status | Evidence |
|---|---|---|---|
| F1 | Providers differ in retry, signature and webhook mechanisms | **Verified** | [G1–G4] |
| F2 | Sandbox webhook retries do not match production behaviour | **Verified** | [G2] |
| F3 | Card payments in Kazakhstan are predominantly cashless and the share keeps growing | **Verified** | [G12] |
| F4 | Event-based consistency is hard to implement correctly in application code | **Verified** (literature) | [S7, S9] |
| A1 | Developers spend significant effort on each additional provider | Assumption → H1 | Interviews |
| A2 | Duplicate charges on retries are a real risk for small teams | Assumption → H2 | Interviews |
| A3 | Lost webhooks cause wrong order statuses | Assumption → H3 | Interviews |
| A4 | A deterministic mock provider is valuable for QA | Assumption → H4 | Interviews |
| A5 | A unified API reduces client integration code by ≥40% | Assumption → metric M5 | Evaluation (Section 9) |

## 2.5 How the evidence informs the requirements

| Evidence | Requirement(s) |
|---|---|
| F1, A1 | FR-01…FR-06 (unified payment API), FR-07 (provider selection) |
| F1, A2, [S11] | FR-08 (idempotency keys), NFR-02 |
| F1, A3, F4 | FR-10…FR-13 (verified inbound webhooks, outbound notifications with retries) |
| F2, A4 | FR-09 (deterministic mock provider scenarios) |
| A5 | Evaluation metric M5 |
