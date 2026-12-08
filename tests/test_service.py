from decimal import Decimal

from ai_engineering_lab.ai.base import AIProvider
from ai_engineering_lab.ai.mock import MockProvider
from ai_engineering_lab.ai.models import (
    GenerateRequest,
    GenerateResponse,
    ProviderResult,
    TokenUsage,
)
from ai_engineering_lab.ai.service import AIService


class UppercaseProvider(AIProvider):
    def generate(self, prompt: str) -> ProviderResult:
        return ProviderResult(text=prompt.upper())


def test_service_generates_response() -> None:
    # Arrange
    provider = MockProvider()
    service = AIService(provider, "mock")
    request = GenerateRequest(prompt="Hello AI")

    # Act
    result = service.generate(request)

    # Assert
    assert isinstance(result, GenerateResponse)
    assert result.response == "Mock response: Hello AI"
    assert result.provider == "mock"


def test_service_handles_multiple_requests() -> None:
    provider = MockProvider()
    service = AIService(provider, "mock")

    prompts = ["Hello", "How are you?", "Explain Python."]
    expected_responses = [
        "Mock response: Hello",
        "Mock response: How are you?",
        "Mock response: Explain Python.",
    ]

    for prompt, expected in zip(prompts, expected_responses):
        request = GenerateRequest(prompt=prompt)
        result = service.generate(request)

        assert isinstance(result, GenerateResponse)
        assert result.response == expected
        assert result.provider == "mock"


def test_service_supports_alternative_provider() -> None:
    provider = UppercaseProvider()
    service = AIService(provider, "uppercase")
    request = GenerateRequest(prompt="Hello AI")

    result = service.generate(request)

    assert isinstance(result, GenerateResponse)
    assert result.response == "HELLO AI"
    assert result.provider == "uppercase"


class UsageProvider(AIProvider):
    def __init__(self, usage: TokenUsage) -> None:
        self._usage = usage

    def generate(self, prompt: str) -> ProviderResult:
        return ProviderResult(text="ok", usage=self._usage)


def test_service_mock_usage_and_cost_unavailable() -> None:
    service = AIService(MockProvider(), "mock", Decimal(1), Decimal(2))

    result = service.generate(GenerateRequest(prompt="Hi"))

    assert result.usage == TokenUsage()
    assert result.estimated_cost_usd is None


def test_service_estimates_cost_from_usage_and_pricing() -> None:
    usage = TokenUsage(input_tokens=1000, output_tokens=500, total_tokens=1500)
    service = AIService(UsageProvider(usage), "openai", Decimal(2), Decimal(10))

    result = service.generate(GenerateRequest(prompt="Hi"))

    assert result.usage == usage
    assert result.estimated_cost_usd == 0.007


def test_service_cost_unavailable_without_pricing_or_full_usage() -> None:
    full = TokenUsage(input_tokens=10, output_tokens=5, total_tokens=15)
    partial = TokenUsage(input_tokens=10)

    unpriced = AIService(UsageProvider(full), "openai")
    partial_usage = AIService(UsageProvider(partial), "openai", Decimal(2), Decimal(10))

    assert unpriced.generate(GenerateRequest(prompt="Hi")).estimated_cost_usd is None
    result = partial_usage.generate(GenerateRequest(prompt="Hi"))
    assert result.estimated_cost_usd is None
    assert result.response == "ok"
