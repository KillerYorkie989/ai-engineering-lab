from ai_engineering_lab.ai.base import AIProvider
from ai_engineering_lab.ai.mock import MockProvider


def create_provider(provider_name: str) -> AIProvider:
    if provider_name == "mock":
        return MockProvider()

    raise ValueError(f"Unsupported AI provider: {provider_name}")
