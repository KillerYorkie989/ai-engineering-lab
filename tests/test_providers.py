import pytest

from ai_engineering_lab.ai.base import AIProvider
from ai_engineering_lab.ai.mock import MockProvider


def test_mock_provider_generates_response() -> None:
    provider = MockProvider()
    prompt = "Hello, AI!"

    result = provider.generate(prompt)

    assert result.text == "Mock response: Hello, AI!"


@pytest.mark.parametrize(
    ("prompt", "expected"),
    [
        ("Hello", "Mock response: Hello"),
        ("", "Mock response: "),
        ("123", "Mock response: 123"),
        ("Explain Python.", "Mock response: Explain Python."),
    ],
)
def test_mock_provider_handles_different_prompts(prompt: str, expected: str) -> None:
    provider = MockProvider()

    result = provider.generate(prompt)

    assert result.text == expected


def test_mock_provider_reports_no_usage() -> None:
    result = MockProvider().generate("Hi")

    assert result.usage.input_tokens is None
    assert result.usage.output_tokens is None
    assert result.usage.total_tokens is None


def test_mock_provider_implements_interface() -> None:
    provider: AIProvider = MockProvider()
    prompt = "Test prompt"

    result = provider.generate(prompt)

    assert isinstance(result.text, str)


def test_ai_provider_cannot_be_instantiated() -> None:
    with pytest.raises(TypeError):
        AIProvider()  # type: ignore
