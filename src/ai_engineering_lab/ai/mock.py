from ai_engineering_lab.ai.base import AIProvider
from ai_engineering_lab.ai.models import ProviderResult


class MockProvider(AIProvider):
    """Simulated AI provider for local development."""

    def generate(self, prompt: str) -> ProviderResult:
        """Return a deterministic mock response with no usage data."""
        return ProviderResult(text=f"Mock response: {prompt}")
