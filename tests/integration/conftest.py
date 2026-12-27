# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
import pytest


@pytest.fixture
def processing_payment(db, merchant):
    db.execute("INSERT INTO payments (id, merchant_id, status, amount, currency, provider) "
               "VALUES ('pay_1', %s, 'processing', 1000, 'KZT', 'stripe')", (merchant["id"],))
