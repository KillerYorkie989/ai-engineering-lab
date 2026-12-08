import math
import os
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class Settings:
    ai_provider: str = "mock"
    openai_api_key: str | None = field(
        default=None,
        repr=False,
    )
    openai_model: str = "gpt-6-luna"
    openai_max_output_tokens: int = 500
    openai_timeout_seconds: float = 30.0
    openai_max_retries: int = 2
    openai_input_price_per_million: Decimal | None = None
    openai_output_price_per_million: Decimal | None = None


def _read_timeout() -> float:
    raw = os.getenv("OPENAI_TIMEOUT_SECONDS", "30")
    try:
        value = float(raw)
    except ValueError as exc:
        raise ValueError("OPENAI_TIMEOUT_SECONDS must be a number") from exc

    if not math.isfinite(value) or not 0 < value <= 300:
        raise ValueError("OPENAI_TIMEOUT_SECONDS must be between 0 and 300")
    return value


def _read_max_retries() -> int:
    raw = os.getenv("OPENAI_MAX_RETRIES", "2")
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError("OPENAI_MAX_RETRIES must be an integer") from exc

    if not 0 <= value <= 5:
        raise ValueError("OPENAI_MAX_RETRIES must be between 0 and 5")
    return value


def _read_price(name: str) -> Decimal | None:
    raw = os.getenv(name, "").strip()
    if not raw:
        return None

    try:
        value = Decimal(raw)
    except InvalidOperation as exc:
        raise ValueError(f"{name} must be a number") from exc

    if not value.is_finite() or value < 0:
        raise ValueError(f"{name} must be a finite number >= 0")
    return value


def load_settings() -> Settings:
    openai_model = os.getenv(
        "OPENAI_MODEL",
        "gpt-6-luna",
    ).strip()

    if not openai_model:
        raise ValueError("OPENAI_MODEL must not be empty")

    raw_max_output_tokens = os.getenv(
        "OPENAI_MAX_OUTPUT_TOKENS",
        "500",
    )

    try:
        max_output_tokens = int(raw_max_output_tokens)
    except ValueError as exc:
        raise ValueError("OPENAI_MAX_OUTPUT_TOKENS must be an integer") from exc

    if not 1 <= max_output_tokens <= 4096:
        raise ValueError("OPENAI_MAX_OUTPUT_TOKENS must be between 1 and 4096")

    return Settings(
        ai_provider=os.getenv("AI_PROVIDER", "mock"),
        openai_api_key=os.getenv("OPENAI_API_KEY") or None,
        openai_model=openai_model,
        openai_max_output_tokens=max_output_tokens,
        openai_timeout_seconds=_read_timeout(),
        openai_max_retries=_read_max_retries(),
        openai_input_price_per_million=_read_price("OPENAI_INPUT_PRICE_PER_MILLION"),
        openai_output_price_per_million=_read_price("OPENAI_OUTPUT_PRICE_PER_MILLION"),
    )
