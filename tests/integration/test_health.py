"""Integration tests for health endpoints."""

from fastapi.testclient import TestClient


def test_health_returns_ok(app_client: TestClient) -> None:
    """GET /health should return 200 with status ok."""
    response = app_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_returns_status_and_gpu(app_client: TestClient) -> None:
    """GET /ready should return 200 with status and gpu keys."""
    response = app_client.get("/ready")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ready"
    assert "gpu" in body
    assert isinstance(body["gpu"], bool)
