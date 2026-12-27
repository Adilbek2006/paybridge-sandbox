-- AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
-- Tables of the core scenario (diagrams/src/06-er-model.puml). Owner: Adilbek (payments), Nurbol (events, outbox).
CREATE TABLE IF NOT EXISTS merchants (
    id             text PRIMARY KEY,
    name           text NOT NULL,
    key_hash       text NOT NULL UNIQUE,      -- SHA-256 of the API key, never the key itself (FR-01)
    webhook_url    text,
    webhook_secret text NOT NULL,             -- needed in clear text to sign; encryption is planned (DIP-35)
    created_at     timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS payments (
    id                  text PRIMARY KEY,
    merchant_id         text NOT NULL REFERENCES merchants(id),
    status              text NOT NULL,
    amount              bigint NOT NULL CHECK (amount > 0),
    currency            char(3) NOT NULL,
    amount_refunded     bigint NOT NULL DEFAULT 0 CHECK (amount_refunded BETWEEN 0 AND amount),
    provider            text NOT NULL,
    provider_payment_id text,
    checkout_url        text,
    description         text,
    metadata            jsonb NOT NULL DEFAULT '{}',
    created_at          timestamptz NOT NULL DEFAULT now(),
    updated_at          timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS payments_by_merchant ON payments (merchant_id, created_at DESC);

CREATE TABLE IF NOT EXISTS status_history (
    id          bigserial PRIMARY KEY,
    payment_id  text NOT NULL REFERENCES payments(id),
    from_status text,
    to_status   text NOT NULL,
    source      text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- The primary key makes a repeated request wait for the first one and then reuse its answer (FR-08).
CREATE TABLE IF NOT EXISTS idempotency_keys (
    merchant_id   text NOT NULL REFERENCES merchants(id),
    endpoint      text NOT NULL,
    key           text NOT NULL,
    request_hash  text NOT NULL,
    response_code int,
    response_body jsonb,
    created_at    timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (merchant_id, endpoint, key)
);

-- The primary key makes duplicate provider webhooks harmless (FR-11).
CREATE TABLE IF NOT EXISTS provider_events (
    provider    text NOT NULL,
    event_id    text NOT NULL,
    payment_id  text NOT NULL,
    outcome     text NOT NULL,                -- applied | illegal_transition
    received_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (provider, event_id)
);

CREATE TABLE IF NOT EXISTS outbox_events (
    id              text PRIMARY KEY,
    payment_id      text NOT NULL REFERENCES payments(id),
    type            text NOT NULL,
    payload         text NOT NULL,            -- exact bytes that are signed and sent
    status          text NOT NULL DEFAULT 'pending',  -- pending | delivered | failed
    attempts        int  NOT NULL DEFAULT 0,
    next_attempt_at timestamptz NOT NULL DEFAULT now(),
    created_at      timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX IF NOT EXISTS outbox_due ON outbox_events (next_attempt_at) WHERE status = 'pending';

CREATE TABLE IF NOT EXISTS delivery_attempts (
    id              bigserial PRIMARY KEY,
    outbox_event_id text NOT NULL REFERENCES outbox_events(id),
    http_status     int,                      -- NULL when no response was received
    latency_ms      int NOT NULL,
    error           text,
    created_at      timestamptz NOT NULL DEFAULT now()
);
