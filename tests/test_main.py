"""Tests for the endpoints defined in ``ai_engineering_lab.main``."""

from typing import Any

import pytest
from fastapi.testclient import TestClient

CALCULATE_URL = "/calculate"


def _expected_results(a: float, b: float) -> dict[str, Any]:
    """Return the four results the /calculate endpoint should produce."""
    return {
        "addition": a + b,
        "subtraction": a - b,
        "multiplication": a * b,
        "division": a / b if b != 0 else None,
    }


# ---------------------------------------------------------------------------
# Scenarios 1 & 2: home and health endpoints
# ---------------------------------------------------------------------------


def test_home_returns_welcome_payload(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to AI Engineering",
        "developer": "Keith York",
        "status": "running",
    }


def test_health_reports_healthy(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


# ---------------------------------------------------------------------------
# Scenarios 3-6: successful calculations
# ---------------------------------------------------------------------------


def test_calculate_with_positive_integers_returns_all_four_results(
    client: TestClient,
) -> None:
    response = client.get(CALCULATE_URL, params={"a": 10, "b": 2})

    assert response.status_code == 200
    assert response.json() == {
        "addition": 12.0,
        "subtraction": 8.0,
        "multiplication": 20.0,
        "division": 5.0,
    }


@pytest.mark.parametrize(
    "b", ["0", "0.0", "-0"], ids=["int-zero", "float-zero", "negative-zero"]
)
def test_calculate_division_by_zero_returns_null_division(
    client: TestClient, b: str
) -> None:
    response = client.get(CALCULATE_URL, params={"a": "10", "b": b})

    assert response.status_code == 200
    assert response.json() == {
        "addition": 10.0,
        "subtraction": 10.0,
        "multiplication": 0.0,
        "division": None,
    }


@pytest.mark.parametrize(
    ("a", "b"),
    [
        pytest.param(-6, 3, id="negative-a"),
        pytest.param(6, -3, id="negative-b"),
        pytest.param(-6, -3, id="both-negative"),
    ],
)
def test_calculate_with_negative_numbers(client: TestClient, a: int, b: int) -> None:
    response = client.get(CALCULATE_URL, params={"a": a, "b": b})

    assert response.status_code == 200
    assert response.json() == _expected_results(a, b)


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        pytest.param(
            0.1,
            0.2,
            {
                "addition": 0.3,
                "subtraction": -0.1,
                "multiplication": 0.02,
                "division": 0.5,
            },
            id="binary-float-imprecision",
        ),
        pytest.param(
            2.5,
            0.5,
            {
                "addition": 3.0,
                "subtraction": 2.0,
                "multiplication": 1.25,
                "division": 5.0,
            },
            id="exact-decimals",
        ),
        pytest.param(
            -1.5,
            0.25,
            {
                "addition": -1.25,
                "subtraction": -1.75,
                "multiplication": -0.375,
                "division": -6.0,
            },
            id="negative-decimal",
        ),
    ],
)
def test_calculate_with_decimal_numbers(
    client: TestClient, a: float, b: float, expected: dict[str, float]
) -> None:
    response = client.get(CALCULATE_URL, params={"a": a, "b": b})

    assert response.status_code == 200
    # Floats are stored in binary, so 0.1 + 0.2 == 0.30000000000000004.
    # pytest.approx compares within a small tolerance instead of exactly.
    assert response.json() == pytest.approx(expected)


# ---------------------------------------------------------------------------
# Scenarios 7 & 8: request validation errors (handled by FastAPI/Pydantic)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("params", "bad_field"),
    [
        pytest.param({"a": "abc", "b": "1"}, "a", id="text-in-a"),
        pytest.param({"a": "1", "b": "xyz"}, "b", id="text-in-b"),
        pytest.param({"a": "", "b": "1"}, "a", id="empty-string"),
        pytest.param({"a": "1,5", "b": "1"}, "a", id="comma-decimal-separator"),
        pytest.param({"a": "true", "b": "1"}, "a", id="boolean-text"),
    ],
)
def test_calculate_rejects_non_numeric_input(
    client: TestClient, params: dict[str, str], bad_field: str
) -> None:
    response = client.get(CALCULATE_URL, params=params)

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert len(errors) == 1
    assert errors[0]["type"] == "float_parsing"
    assert errors[0]["loc"] == ["query", bad_field]


@pytest.mark.parametrize(
    ("params", "missing_fields"),
    [
        pytest.param({}, ["a", "b"], id="no-params"),
        pytest.param({"b": "1"}, ["a"], id="missing-a"),
        pytest.param({"a": "1"}, ["b"], id="missing-b"),
    ],
)
def test_calculate_rejects_missing_parameters(
    client: TestClient, params: dict[str, str], missing_fields: list[str]
) -> None:
    response = client.get(CALCULATE_URL, params=params)

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert [error["type"] for error in errors] == ["missing"] * len(missing_fields)
    assert [error["loc"] for error in errors] == [["query", f] for f in missing_fields]


# ---------------------------------------------------------------------------
# Known defects: documented with strict xfail (see each reason)
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Numerical safety and overflow regression tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("params", "bad_field"),
    [
        pytest.param({"a": "inf", "b": "1"}, "a", id="inf"),
        pytest.param({"a": "-inf", "b": "1"}, "a", id="negative-inf"),
        pytest.param({"a": "nan", "b": "1"}, "a", id="nan"),
        pytest.param({"a": "1", "b": "NaN"}, "b", id="nan-in-b"),
    ],
)
def test_calculate_rejects_non_finite_input_with_422(
    client: TestClient, params: dict[str, str], bad_field: str
) -> None:
    response = client.get(CALCULATE_URL, params=params)

    assert response.status_code == 422

    errors = response.json()["detail"]

    assert len(errors) == 1
    assert errors[0]["type"] == "finite_number"
    assert errors[0]["loc"] == ["query", bad_field]


@pytest.mark.parametrize(
    ("params", "operation"),
    [
        pytest.param(
            {"a": "1e308", "b": "10"},
            "multiplication",
            id="multiplication-overflow",
        ),
        pytest.param(
            {"a": "1e308", "b": "1e308"},
            "addition",
            id="addition-overflow",
        ),
        pytest.param(
            {"a": "1e308", "b": "1e-10"},
            "division",
            id="division-overflow",
        ),
    ],
)
def test_calculate_overflow_returns_controlled_400(
    client: TestClient, params: dict[str, str], operation: str
) -> None:
    response = client.get(CALCULATE_URL, params=params)

    assert response.status_code == 400
    assert response.json() == {"detail": f"{operation} result is out of range"}
