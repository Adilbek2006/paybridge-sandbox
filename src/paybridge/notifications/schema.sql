-- AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
-- Proof-of-concept subset of the data model (diagrams/src/06-er-model.puml).
-- DIP-20 replaces this file with Alembic migrations.
CREATE TABLE IF NOT EXISTS payments (
    id          text PRIMARY KEY,
    status      text NOT NULL,
    amount      bigint NOT NULL CHECK (amount > 0),
    currency    char(3) NOT NULL,
    webhook_url text NOT NULL            -- lives in merchants in the full model
);

CREATE TABLE IF NOT EXISTS status_history (
    id          bigserial PRIMARY KEY,
    payment_id  text NOT NULL REFERENCES payments(id),
    from_status text,
    to_status   text NOT NULL,
    source      text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);

-- The primary key is what makes duplicate provider webhooks harmless (FR-11).
CREATE TABLE IF NOT EXISTS provider_events (
    provider    text NOT NULL,
    event_id    text NOT NULL,
    payment_id  text NOT NULL,
    outcome     text NOT NULL,           -- applied | illegal_transition
    received_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (provider, event_id)
);

CREATE TABLE IF NOT EXISTS outbox_events (
    id              text PRIMARY KEY,
    payment_id      text NOT NULL REFERENCES payments(id),
    type            text NOT NULL,
    payload         text NOT NULL,       -- exact bytes that are signed and sent
    status          text NOT NULL DEFAULT 'pending',  -- pending | delivered | failed
    attempts        int  NOT NULL DEFAULT 0,
    next_attempt_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS outbox_due ON outbox_events (next_attempt_at) WHERE status = 'pending';

CREATE TABLE IF NOT EXISTS delivery_attempts (
    id              bigserial PRIMARY KEY,
    outbox_event_id text NOT NULL REFERENCES outbox_events(id),
    http_status     int,                 -- NULL when no response was received
    latency_ms      int NOT NULL,
    error           text,
    created_at      timestamptz NOT NULL DEFAULT now()
);
