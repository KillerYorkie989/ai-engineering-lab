"""Tests for the static playground UI and its config endpoint."""

from fastapi.testclient import TestClient


def test_playground_page_is_served(client: TestClient) -> None:
    response = client.get("/playground")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "AI Engineering Lab" in response.text


def test_playground_assets_are_served(client: TestClient) -> None:
    css = client.get("/playground/static/style.css")
    js = client.get("/playground/static/app.js")

    assert css.status_code == 200
    assert "text/css" in css.headers["content-type"]
    assert js.status_code == 200
    assert "javascript" in js.headers["content-type"]


def test_playground_config_exposes_only_provider(client: TestClient) -> None:
    response = client.get("/playground/config")

    assert response.status_code == 200
    body = response.json()
    assert list(body) == ["provider"]
    assert isinstance(body["provider"], str)


def test_root_contract_is_unchanged(client: TestClient) -> None:
    assert client.get("/").json() == {
        "message": "Welcome to AI Engineering",
        "developer": "Keith York",
        "status": "running",
    }
