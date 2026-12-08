from abc import ABC, abstractmethod

from ai_engineering_lab.ai.models import ProviderResult


class AIProvider(ABC):
    """Base interface for all AI providers."""

    @abstractmethod
    def generate(self, prompt: str) -> ProviderResult:
        """Generate a response from a text prompt."""
        raise NotImplementedError
