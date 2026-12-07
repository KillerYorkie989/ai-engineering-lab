import pytest

from ai_engineering_lab.ai.base import AIProvider
from ai_engineering_lab.ai.factory import create_provider
from ai_engineering_lab.ai.mock import MockProvider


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

    assert result == f"Mock response: {prompt}"


@pytest.mark.parametrize(
    "provider_name",
    ["openai", "anthropic", "unknown", ""],
)
def test_unsupported_provider(
    provider_name: str,
) -> None:
    with pytest.raises(ValueError) as exc_info:
        create_provider(provider_name)

    assert str(exc_info.value) == (f"Unsupported AI provider: {provider_name}")
