import dataclasses

import pytest

from ai_engineering_lab.config import load_settings


def test_default_provider(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    monkeypatch.delenv("AI_PROVIDER", raising=False)

    # Act
    settings = load_settings()

    # Assert
    assert settings.ai_provider == "mock"


def test_configured_provider(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    monkeypatch.setenv("AI_PROVIDER", "openai")

    # Act
    settings = load_settings()

    # Assert
    assert settings.ai_provider == "openai"


def test_alternative_provider(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    monkeypatch.setenv("AI_PROVIDER", "anthropic")

    # Act
    settings = load_settings()

    # Assert
    assert settings.ai_provider == "anthropic"


def test_immutable_settings() -> None:
    settings = load_settings()

    with pytest.raises(dataclasses.FrozenInstanceError):
        settings.ai_provider = "new_provider"
