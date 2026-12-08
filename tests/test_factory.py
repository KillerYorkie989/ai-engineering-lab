import pytest

from ai_engineering_lab.ai.base import AIProvider
from ai_engineering_lab.ai.factory import create_provider
from ai_engineering_lab.ai.mock import MockProvider
from ai_engineering_lab.ai.openai_provider import OpenAIProvider


def test_create_mock_provider() -> None:
    # Act
    provider = create_provider("mock")

    # Assert
    assert isinstance(provider, MockProvider)
    assert isinstance(provider, AIProvider)


def test_mock_provider_generate() -> None:
    provider = create_provider("mock")
    prompt = "Hello, AI!"

    result = provider.generate(prompt)

    assert result.text == f"Mock response: {prompt}"


@pytest.mark.parametrize(
    "provider_name",
    ["anthropic", "unknown", ""],
)
def test_unsupported_provider(
    provider_name: str,
) -> None:
    with pytest.raises(ValueError) as exc_info:
        create_provider(provider_name)

    assert str(exc_info.value) == (f"Unsupported AI provider: {provider_name}")


def test_create_openai_provider() -> None:
    # Act
    provider = create_provider("openai", api_key="test_key", model="test-model")
    assert isinstance(provider, OpenAIProvider)


def test_openai_provider_requires_api_key() -> None:
    with pytest.raises(ValueError) as exc_info:
        create_provider("openai")

    assert str(exc_info.value) == "OPENAI_API_KEY is required"


def test_mock_provider_does_not_require_api_key() -> None:
    provider = create_provider("mock", api_key=None)

    assert isinstance(provider, MockProvider)


def test_factory_forwards_openai_configuration():
    provider = create_provider(
        "openai",
        api_key="fake-test-key",
        model="factory-test-model",
        max_output_tokens=2500,
    )

    assert isinstance(provider, OpenAIProvider)
    assert provider._model == "factory-test-model"
    assert provider._max_output_tokens == 2500


def test_mock_provider_ignores_openai_configuration():
    provider = create_provider(
        "mock",
        api_key=None,
        model="unused-model",
        max_output_tokens=2500,
    )

    assert isinstance(provider, MockProvider)
    assert provider.generate("Hello").text == "Mock response: Hello"
