from fastapi.testclient import TestClient

from app.api import app

client = TestClient(app)


def test_health_returns_200():
    response = client.get("/")
    assert response.status_code == 200


def test_health_status_ok():
    response = client.get("/")
    data = response.json()
    assert data["status"] == "ok"


def test_health_service_name():
    response = client.get("/")
    data = response.json()
    assert data["service"] == "amazon-ads-analyzer"
