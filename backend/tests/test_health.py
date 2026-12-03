from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_constants_has_8_classes():
    data = client.get("/constants").json()
    assert len(data["classes"]) == 8
