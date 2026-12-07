"""Shared pytest fixtures for the AI Engineering Lab test suite.

pytest discovers this file automatically; any fixture defined here can be
requested by name as a parameter in any test under ``tests/``.
"""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from ai_engineering_lab.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    """A TestClient that re-raises unhandled server exceptions.

    This is the default and preferred behavior: if the app crashes, the test
    fails loudly with the real traceback instead of a vague HTTP 500.
    The ``with`` block runs the app's startup and shutdown (lifespan) events.
    """
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def http_client() -> Iterator[TestClient]:
    """A TestClient that converts unhandled exceptions into HTTP 500 responses.

    Use this only when a test must observe the status code a real HTTP client
    would receive from a crashing endpoint (e.g. documenting known defects).
    """
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
