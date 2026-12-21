from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_liveness() -> None:
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "alive"}

def test_root_metadata() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["focus"] == "Smart Water & Dams"
