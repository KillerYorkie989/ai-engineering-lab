from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    OpenAIError,
    PermissionDeniedError,
    RateLimitError,
)

from ai_engineering_lab.ai.base import AIProvider
from ai_engineering_lab.ai.errors import (
    AIAuthenticationError,
    AIConnectionError,
    AIProviderError,
    AIQuotaExceededError,
    AIRateLimitError,
    AIResponseError,
    AITimeoutError,
    AIUpstreamError,
)
from ai_engineering_lab.ai.models import ProviderResult, TokenUsage


def _token_count(value: object) -> int | None:
    if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
        return value
    return None


def _extract_usage(response: object) -> TokenUsage:
    usage = getattr(response, "usage", None)

    return TokenUsage(
        input_tokens=_token_count(getattr(usage, "input_tokens", None)),
        output_tokens=_token_count(getattr(usage, "output_tokens", None)),
        total_tokens=_token_count(getattr(usage, "total_tokens", None)),
    )


def _translate_error(exc: OpenAIError) -> AIProviderError:
    # Order matters: APITimeoutError subclasses APIConnectionError.
    if isinstance(exc, APITimeoutError):
        return AITimeoutError()
    if isinstance(exc, APIConnectionError):
        return AIConnectionError()
    if isinstance(exc, (AuthenticationError, PermissionDeniedError)):
        return AIAuthenticationError()
    if isinstance(exc, RateLimitError):
        if getattr(exc, "code", None) == "insufficient_quota":
            return AIQuotaExceededError()
        return AIRateLimitError()
    if isinstance(exc, APIStatusError):
        return AIUpstreamError()
    return AIProviderError()


class OpenAIProvider(AIProvider):
    """OpenAI provider implementation."""

    def __init__(
        self,
        api_key: str | None,
        model: str,
        max_output_tokens: int = 500,
        timeout_seconds: float = 30.0,
        max_retries: int = 2,
    ) -> None:
        if not api_key or not api_key.strip():
            raise ValueError("OPENAI_API_KEY is required")

        # Retries are delegated to the SDK; no additional retry layer exists.
        self._client = OpenAI(
            api_key=api_key,
            timeout=timeout_seconds,
            max_retries=max_retries,
        )
        self._model = model
        self._max_output_tokens = max_output_tokens

    def generate(self, prompt: str) -> ProviderResult:
        try:
            response = self._client.responses.create(
                model=self._model,
                input=prompt,
                max_output_tokens=self._max_output_tokens,
                store=False,
            )
        except OpenAIError as exc:
            raise _translate_error(exc) from exc

        output_text = response.output_text

        if not isinstance(output_text, str) or not output_text.strip():
            raise AIResponseError()

        return ProviderResult(
            text=output_text,
            usage=_extract_usage(response),
        )
