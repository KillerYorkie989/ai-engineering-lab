from unittest.mock import patch

from fastapi.testclient import TestClient

from ai_engineering_lab.ai.errors import AIRateLimitError, AITimeoutError
from ai_engineering_lab.main import ai_service

NO_USAGE = {"input_tokens": None, "output_tokens": None, "total_tokens": None}


def test_generate_returns_mock_response(
    client: TestClient,
) -> None:
    # Arrange
    payload = {"prompt": "Explain Python."}

    # Act
    response = client.post("/generate", json=payload)

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "response": "Mock response: Explain Python.",
        "provider": "mock",
        "usage": NO_USAGE,
        "estimated_cost_usd": None,
    }


def test_empty_prompt_returns_422(client: TestClient) -> None:
    # Arrange
    payload = {"prompt": ""}

    # Act
    response = client.post("/generate", json=payload)

    # Assert
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "prompt"]


def test_missing_prompt_returns_422(client: TestClient) -> None:
    # Arrange
    payload = {}

    # Act
    response = client.post("/generate", json=payload)

    # Assert
    assert response.status_code == 422


def test_non_string_prompt_returns_422(client: TestClient) -> None:
    # Arrange
    payload = {"prompt": 123}  # Non-string prompt

    # Act
    response = client.post("/generate", json=payload)

    # Assert
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "prompt"]


def test_oversized_prompt_returns_422(client: TestClient) -> None:
    # Arrange
    payload = {"prompt": "a" * 2001}  # Oversized prompt

    # Act
    response = client.post("/generate", json=payload)

    # Assert
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert errors[0]["loc"] == ["body", "prompt"]


def test_minimum_valid_prompt_length(client: TestClient) -> None:
    # Arrange
    payload = {"prompt": "a"}  # Minimum valid prompt length

    # Act
    response = client.post("/generate", json=payload)

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "response": "Mock response: a",
        "provider": "mock",
        "usage": NO_USAGE,
        "estimated_cost_usd": None,
    }


def test_maximum_valid_prompt_length(client: TestClient) -> None:
    # Arrange
    payload = {"prompt": "a" * 2000}  # Maximum valid prompt length

    # Act
    response = client.post("/generate", json=payload)

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "response": f"Mock response: {payload['prompt']}",
        "provider": "mock",
        "usage": NO_USAGE,
        "estimated_cost_usd": None,
    }


def test_provider_error_returns_safe_response(
    http_client: TestClient,
) -> None:
    error = AITimeoutError()
    error.__cause__ = RuntimeError("sk-secret upstream body")

    with patch.object(ai_service.provider, "generate", side_effect=error):
        response = http_client.post("/generate", json={"prompt": "Hi"})

    assert response.status_code == 504
    assert response.json() == {"detail": AITimeoutError.public_message}
    assert "sk-secret" not in response.text


def test_provider_error_status_matches_error_type(
    http_client: TestClient,
) -> None:
    with patch.object(ai_service.provider, "generate", side_effect=AIRateLimitError()):
        response = http_client.post("/generate", json={"prompt": "Hi"})

    assert response.status_code == 429
