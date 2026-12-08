class AIProviderError(Exception):
    """Provider-independent application error with a client-safe message."""

    status_code: int = 502
    public_message: str = "The AI provider failed to process the request"


class AIAuthenticationError(AIProviderError):
    status_code = 502
    public_message = "The AI provider rejected the service credentials"


class AIRateLimitError(AIProviderError):
    status_code = 429
    public_message = "The AI provider is rate limiting requests; retry later"


class AIQuotaExceededError(AIProviderError):
    status_code = 503
    public_message = "The AI provider quota is exhausted"


class AITimeoutError(AIProviderError):
    status_code = 504
    public_message = "The AI provider timed out"


class AIConnectionError(AIProviderError):
    status_code = 503
    public_message = "The AI provider is unreachable"


class AIUpstreamError(AIProviderError):
    status_code = 502
    public_message = "The AI provider returned an error"


class AIResponseError(AIProviderError):
    status_code = 502
    public_message = "The AI provider returned an invalid response"
