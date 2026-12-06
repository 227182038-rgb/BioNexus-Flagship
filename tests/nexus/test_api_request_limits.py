"""Regression tests for SEC-004: API field and body limits."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from nexus.api.app import app, set_nexus
from nexus.core.config import config
from nexus.providers.dummy import DummyProvider
from nexus.sdk import Nexus


@pytest.fixture()
def client() -> TestClient:
    set_nexus(Nexus(provider=DummyProvider(responder="bounded")))
    return TestClient(app, raise_server_exceptions=False)


def test_oversized_question_is_rejected(client: TestClient) -> None:
    response = client.post("/api/interpret", json={"question": "A" * 20_001})
    assert response.status_code == 422


def test_empty_question_is_rejected(client: TestClient) -> None:
    response = client.post("/api/interpret", json={"question": "   "})
    assert response.status_code == 422


def test_oversized_claim_is_rejected(client: TestClient) -> None:
    response = client.post("/api/validate", json={"claim": "A" * 20_001})
    assert response.status_code == 422


def test_oversized_index_content_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/api/index",
        json={
            "source_uri": "pubmed:1",
            "title": "t",
            "content": "A" * 1_000_001,
        },
    )
    assert response.status_code == 422


@pytest.mark.parametrize("limit", [0, -5, 101, 100_000_000])
def test_search_limit_must_be_bounded(client: TestClient, limit: int) -> None:
    response = client.get("/api/search", params={"q": "BRCA1", "limit": limit})
    assert response.status_code == 422


def test_search_query_length_is_bounded(client: TestClient) -> None:
    response = client.get("/api/search", params={"q": "A" * 2_001})
    assert response.status_code == 422


def test_report_question_count_is_bounded(client: TestClient) -> None:
    response = client.post(
        "/api/report",
        json={"title": "t", "questions": ["q"] * 101},
    )
    assert response.status_code == 422


def test_report_question_length_is_bounded(client: TestClient) -> None:
    response = client.post(
        "/api/report",
        json={"title": "t", "questions": ["A" * 20_001]},
    )
    assert response.status_code == 422


def test_oversized_request_body_is_rejected(client: TestClient) -> None:
    payload = b"x" * (config.api.max_request_bytes + 1)
    response = client.post(
        "/api/interpret",
        content=payload,
        headers={"content-type": "application/json"},
    )
    assert response.status_code == 413


def test_normal_request_still_succeeds(client: TestClient) -> None:
    response = client.post("/api/interpret", json={"question": "What is BRCA1?"})
    assert response.status_code == 200
