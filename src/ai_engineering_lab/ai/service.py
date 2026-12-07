from ai_engineering_lab.ai.base import AIProvider
from ai_engineering_lab.ai.models import (
    GenerateRequest,
    GenerateResponse,
)


class AIService:
    def __init__(
        self,
        provider: AIProvider,
        provider_name: str,
    ) -> None:
        self.provider = provider
        self.provider_name = provider_name

    def generate(
        self,
        request: GenerateRequest,
    ) -> GenerateResponse:
        result = self.provider.generate(request.prompt)

        return GenerateResponse(
            response=result,
            provider=self.provider_name,
        )
