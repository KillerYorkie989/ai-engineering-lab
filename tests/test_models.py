import pytest
from pydantic import ValidationError

from ai_engineering_lab.ai.models import (
    GenerateRequest,
    GenerateResponse,
)


def test_generate_request_accepts_valid_prompt() -> None:
    request = GenerateRequest(prompt="Explain Python.")

    assert request.prompt == "Explain Python."


@pytest.mark.parametrize(
    "prompt",
    ["", "a" * 2001],
    ids=["empty-prompt", "oversized-prompt"],
)
def test_generate_request_rejects_invalid_prompt(
    prompt: str,
) -> None:
    with pytest.raises(ValidationError):
        GenerateRequest(prompt=prompt)


def test_generate_response_serialization() -> None:
    response = GenerateResponse(
        response="Example response",
        provider="mock",
    )

    assert response.model_dump() == {
        "response": "Example response",
        "provider": "mock",
        "usage": {
            "input_tokens": None,
            "output_tokens": None,
            "total_tokens": None,
        },
        "estimated_cost_usd": None,
    }


def test_generate_request_rejects_missing_prompt() -> None:
    with pytest.raises(ValidationError):
        GenerateRequest()  # type: ignore


def test_generate_request_accepts_minimum_length_prompt() -> None:
    request = GenerateRequest(prompt="a")

    assert request.prompt == "a"


def test_generate_request_accepts_maximum_length_prompt() -> None:
    request = GenerateRequest(prompt="a" * 2000)

    assert request.prompt == "a" * 2000


def test_generate_request_rejects_non_string_prompt() -> None:
    with pytest.raises(ValidationError):
        GenerateRequest(prompt=123)  # type: ignore
