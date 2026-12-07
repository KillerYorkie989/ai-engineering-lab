from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)


class GenerateResponse(BaseModel):
    response: str
    provider: str
