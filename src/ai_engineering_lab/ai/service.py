from decimal import Decimal

from ai_engineering_lab.ai.base import AIProvider
from ai_engineering_lab.ai.models import (
    GenerateRequest,
    GenerateResponse,
    TokenUsage,
)

_MILLION = Decimal(1_000_000)


def estimate_cost_usd(
    usage: TokenUsage,
    input_price_per_million: Decimal | None,
    output_price_per_million: Decimal | None,
) -> float | None:
    """Return the estimated cost, or None when pricing or usage is incomplete."""
    if (
        input_price_per_million is None
        or output_price_per_million is None
        or usage.input_tokens is None
        or usage.output_tokens is None
    ):
        return None

    cost = (
        Decimal(usage.input_tokens) * input_price_per_million
        + Decimal(usage.output_tokens) * output_price_per_million
    ) / _MILLION
    return float(cost)


class AIService:
    def __init__(
        self,
        provider: AIProvider,
        provider_name: str,
        input_price_per_million: Decimal | None = None,
        output_price_per_million: Decimal | None = None,
    ) -> None:
        self.provider = provider
        self.provider_name = provider_name
        self.input_price_per_million = input_price_per_million
        self.output_price_per_million = output_price_per_million

    def generate(
        self,
        request: GenerateRequest,
    ) -> GenerateResponse:
        result = self.provider.generate(request.prompt)

        return GenerateResponse(
            response=result.text,
            provider=self.provider_name,
            usage=result.usage,
            estimated_cost_usd=estimate_cost_usd(
                result.usage,
                self.input_price_per_million,
                self.output_price_per_million,
            ),
        )
