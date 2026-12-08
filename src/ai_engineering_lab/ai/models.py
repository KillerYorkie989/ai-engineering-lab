from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)


class TokenUsage(BaseModel):
    """Token counts; None means the provider did not report the value."""

    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None


class ProviderResult(BaseModel):
    text: str
    usage: TokenUsage = Field(default_factory=TokenUsage)


class GenerateResponse(BaseModel):
    response: str
    provider: str
    usage: TokenUsage = Field(default_factory=TokenUsage)
    estimated_cost_usd: float | None = None
