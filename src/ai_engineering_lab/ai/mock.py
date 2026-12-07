from ai_engineering_lab.ai.base import AIProvider


class MockProvider(AIProvider):
    """Simulated AI provider for local development."""

    def generate(self, prompt: str) -> str:
        """Return a deterministic mock response."""
        return f"Mock response: {prompt}"
