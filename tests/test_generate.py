from fastapi.testclient import TestClient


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
    }
