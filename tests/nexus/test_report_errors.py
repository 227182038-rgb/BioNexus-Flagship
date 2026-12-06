"""Regression tests for API-001: report failures must not be swallowed."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from nexus.api.app import app, set_nexus
from nexus.providers.base import ProviderError
from nexus.providers.dummy import DummyProvider
from nexus.sdk import Nexus


def _client_with_failing_interpret(error: BaseException) -> TestClient:
    nx = Nexus(provider=DummyProvider())

    def boom(*args: object, **kwargs: object) -> None:
        raise error

    nx.interpret = boom  # type: ignore[method-assign]
    set_nexus(nx)
    return TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize(
    ("error", "expected_status"),
    [
        (ProviderError("provider exploded"), 502),
        (RuntimeError("unknown failure"), 500),
    ],
)
def test_report_failure_is_surfaced(error: BaseException, expected_status: int) -> None:
    client = _client_with_failing_interpret(error)

    response = client.post(
        "/api/report",
        json={"title": "t", "questions": ["q1", "q2"]},
    )

    assert response.status_code == expected_status
    assert "error" in response.json()


def test_report_success_unchanged() -> None:
    set_nexus(Nexus(provider=DummyProvider(responder="report answer")))
    client = TestClient(app, raise_server_exceptions=False)

    response = client.post(
        "/api/report",
        json={"title": "ok", "questions": ["q1"]},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["n_sections"] >= 1
    assert "report answer" in payload["markdown"]
