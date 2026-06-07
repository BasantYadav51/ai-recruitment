"""Tests for FastAPI endpoints"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock


@pytest.fixture
def client():
    with patch("api.main.RecruitmentRAG"), patch("api.main.RecruitmentOrchestrator"):
        from api.main import app
        return TestClient(app)


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
    assert resp.json()["author"] == "Basant Yadav"


def test_upload_rejects_invalid_format(client):
    resp = client.post("/upload-resume", files={"file": ("test.xyz", b"data", "application/octet-stream")})
    assert resp.status_code == 400
