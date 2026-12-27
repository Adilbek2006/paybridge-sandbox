# AI-assisted: Claude Opus 5.6 (Anthropic), 27.12.2026. See docs/ai-log.md
"""Deterministic mock provider (FR-09). Owner: Nurbol.

Without mock_scenario it behaves like Stripe or PayPal: it returns the address of a hosted
checkout page, and the result comes later as a signed webhook. With mock_scenario the result
is decided at once, which makes automated tests simple.
"""
import os

from ..domain.models import CreatePaymentRequest
from ..domain.state_machine import PaymentStatus
from .base import ProviderError, ProviderPaymentResult

SCENARIO_RESULT = {
    "success": PaymentStatus.SUCCEEDED,
    "decline": PaymentStatus.FAILED,
    "delayed_success": PaymentStatus.PROCESSING,
    "duplicate_webhook": PaymentStatus.PROCESSING,
}


class MockProvider:
    name = "mock"

    def create_payment(self, payment_id: str, request: CreatePaymentRequest) -> ProviderPaymentResult:
        if request.mock_scenario is None:
            checkout = os.getenv("MOCK_CHECKOUT_URL", "http://localhost:9000/mockpay")
            return ProviderPaymentResult(f"mock_{payment_id}", PaymentStatus.REQUIRES_ACTION, f"{checkout}/{payment_id}")
        if request.mock_scenario == "timeout":
            raise ProviderError("Mock provider timeout (scenario=timeout)")
        return ProviderPaymentResult(f"mock_{payment_id}", SCENARIO_RESULT[request.mock_scenario])

    def refund(self, provider_payment_id: str, amount: int) -> None:
        return None
