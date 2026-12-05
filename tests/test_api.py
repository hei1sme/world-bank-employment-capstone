from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_country_prediction():
    response = client.get("/predict", params={"country": "USA"})

    assert response.status_code == 200
    body = response.json()
    assert body["country_code"] == "USA"
    assert 0.0 <= body["prediction"] <= 100.0


def test_all_country_prediction():
    response = client.get("/predict")

    assert response.status_code == 200
    body = response.json()
    assert body["scope"] == "all"
    assert 0.0 <= body["prediction"] <= 100.0


def test_unknown_country_is_not_found():
    response = client.get("/predict", params={"country": "ZZZ"})

    assert response.status_code == 404


def test_metrics_endpoint():
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "employment_prediction_requests_total" in response.text
