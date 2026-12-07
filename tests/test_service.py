from ai_engineering_lab.ai.base import AIProvider
from ai_engineering_lab.ai.mock import MockProvider
from ai_engineering_lab.ai.models import (
    GenerateRequest,
    GenerateResponse,
)
from ai_engineering_lab.ai.service import AIService


class UppercaseProvider(AIProvider):
    def generate(self, prompt: str) -> str:
        return prompt.upper()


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
