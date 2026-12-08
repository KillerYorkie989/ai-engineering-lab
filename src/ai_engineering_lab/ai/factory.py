from ai_engineering_lab.ai.base import AIProvider
from ai_engineering_lab.ai.mock import MockProvider
from ai_engineering_lab.ai.openai_provider import OpenAIProvider


def create_provider(
    provider_name: str,
    *,
    api_key: str | None = None,
    model: str = "gpt-6-luna",
    max_output_tokens: int = 500,
    timeout_seconds: float = 30.0,
    max_retries: int = 2,
) -> AIProvider:
    if provider_name == "mock":
        return MockProvider()

    if provider_name == "openai":
        return OpenAIProvider(
            api_key=api_key,
            model=model,
            max_output_tokens=max_output_tokens,
            timeout_seconds=timeout_seconds,
            max_retries=max_retries,
        )

    raise ValueError(f"Unsupported AI provider: {provider_name}")
