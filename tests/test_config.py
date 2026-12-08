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


def test_missing_openai_api_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    # Act
    settings = load_settings()

    # Assert
    assert settings.openai_api_key is None


def test_configured_openai_api_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    monkeypatch.setenv("OPENAI_API_KEY", "test_api_key")

    # Act
    settings = load_settings()

    # Assert
    assert settings.openai_api_key == "test_api_key"


def test_empty_openai_api_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    monkeypatch.setenv("OPENAI_API_KEY", "")

    # Act
    settings = load_settings()

    # Assert
    assert settings.openai_api_key == None


def test_openai_api_key_hidden_from_repr(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Arrange
    monkeypatch.setenv("OPENAI_API_KEY", "test_api_key")

    # Act
    settings = load_settings()

    # Assert
    assert "test_api_key" not in repr(settings)


def test_default_openai_model():
    settings = load_settings()

    assert settings.openai_model == "gpt-6-luna"


def test_default_openai_max_output_tokens():
    settings = load_settings()

    assert settings.openai_max_output_tokens == 500
    assert isinstance(
        settings.openai_max_output_tokens,
        int,
    )


def test_openai_model_from_environment(monkeypatch):
    monkeypatch.setenv(
        "OPENAI_MODEL",
        "custom-test-model",
    )

    settings = load_settings()

    assert settings.openai_model == "custom-test-model"


def test_openai_max_output_tokens_from_environment(
    monkeypatch,
):
    monkeypatch.setenv(
        "OPENAI_MAX_OUTPUT_TOKENS",
        "1500",
    )

    settings = load_settings()

    assert settings.openai_max_output_tokens == 1500
    assert isinstance(
        settings.openai_max_output_tokens,
        int,
    )


@pytest.mark.parametrize("model", ["", "   "])
def test_reject_blank_openai_model(
    monkeypatch,
    model,
):
    monkeypatch.setenv("OPENAI_MODEL", model)

    with pytest.raises(
        ValueError,
        match="OPENAI_MODEL must not be empty",
    ):
        load_settings()


def test_openai_model_whitespace_normalized(
    monkeypatch,
):
    monkeypatch.setenv(
        "OPENAI_MODEL",
        "  test-model  ",
    )

    settings = load_settings()

    assert settings.openai_model == "test-model"


@pytest.mark.parametrize(
    "value",
    [1, 2, 500, 4095, 4096],
)
def test_valid_openai_max_output_tokens(
    monkeypatch,
    value,
):
    monkeypatch.setenv(
        "OPENAI_MAX_OUTPUT_TOKENS",
        str(value),
    )

    settings = load_settings()

    assert settings.openai_max_output_tokens == value


@pytest.mark.parametrize(
    "value",
    ["-1", "0", "4097"],
)
def test_reject_out_of_range_token_limit(
    monkeypatch,
    value,
):
    monkeypatch.setenv(
        "OPENAI_MAX_OUTPUT_TOKENS",
        value,
    )

    with pytest.raises(
        ValueError,
        match=("OPENAI_MAX_OUTPUT_TOKENS must be between 1 and 4096"),
    ):
        load_settings()


@pytest.mark.parametrize(
    "value",
    ["abc", "2.5", ""],
)
def test_reject_non_integer_token_limit(
    monkeypatch,
    value,
):
    monkeypatch.setenv(
        "OPENAI_MAX_OUTPUT_TOKENS",
        value,
    )

    with pytest.raises(
        ValueError,
        match=("OPENAI_MAX_OUTPUT_TOKENS must be an integer"),
    ) as exc_info:
        load_settings()

    assert isinstance(
        exc_info.value.__cause__,
        ValueError,
    )


def test_reliability_and_pricing_defaults(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for name in (
        "OPENAI_TIMEOUT_SECONDS",
        "OPENAI_MAX_RETRIES",
        "OPENAI_INPUT_PRICE_PER_MILLION",
        "OPENAI_OUTPUT_PRICE_PER_MILLION",
    ):
        monkeypatch.delenv(name, raising=False)

    settings = load_settings()

    assert settings.openai_timeout_seconds == 30.0
    assert settings.openai_max_retries == 2
    assert settings.openai_input_price_per_million is None
    assert settings.openai_output_price_per_million is None


def test_reliability_and_pricing_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENAI_TIMEOUT_SECONDS", "10.5")
    monkeypatch.setenv("OPENAI_MAX_RETRIES", "0")
    monkeypatch.setenv("OPENAI_INPUT_PRICE_PER_MILLION", "1.25")
    monkeypatch.setenv("OPENAI_OUTPUT_PRICE_PER_MILLION", "0")

    settings = load_settings()

    assert settings.openai_timeout_seconds == 10.5
    assert settings.openai_max_retries == 0
    assert str(settings.openai_input_price_per_million) == "1.25"
    assert settings.openai_output_price_per_million == 0


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("OPENAI_TIMEOUT_SECONDS", "abc"),
        ("OPENAI_TIMEOUT_SECONDS", "0"),
        ("OPENAI_TIMEOUT_SECONDS", "301"),
        ("OPENAI_TIMEOUT_SECONDS", "nan"),
        ("OPENAI_TIMEOUT_SECONDS", "inf"),
        ("OPENAI_MAX_RETRIES", "x"),
        ("OPENAI_MAX_RETRIES", "-1"),
        ("OPENAI_MAX_RETRIES", "6"),
        ("OPENAI_INPUT_PRICE_PER_MILLION", "abc"),
        ("OPENAI_INPUT_PRICE_PER_MILLION", "-1"),
        ("OPENAI_INPUT_PRICE_PER_MILLION", "NaN"),
        ("OPENAI_OUTPUT_PRICE_PER_MILLION", "Infinity"),
    ],
)
def test_invalid_reliability_and_pricing_rejected(
    name: str,
    value: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(name, value)

    with pytest.raises(ValueError, match=name):
        load_settings()
