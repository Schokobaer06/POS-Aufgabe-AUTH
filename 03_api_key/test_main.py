import pytest
from fastapi.testclient import TestClient

from main import KEY_PREFIX, MEASUREMENTS, STATIONS, app, register_station

client = TestClient(app)
VALUES = {"temperature": 21.5, "humidity": 40}


@pytest.fixture(autouse=True)
def empty_db():
    STATIONS.clear()
    MEASUREMENTS.clear()


def test_key_has_prefix_and_is_stored_only_as_hash():
    key = register_station("garden")
    assert key.startswith(KEY_PREFIX) and len(key) > 40
    assert key not in STATIONS, "never store the key itself"
    assert len(next(iter(STATIONS))) == 64, "expected a SHA-256 hex digest"


def test_reading_is_public():
    assert client.get("/measurements").status_code == 200


@pytest.mark.parametrize("headers", [{}, {"X-API-Key": "wx_guessed"}, {"X-API-Key": "hello"}])
def test_station_routes_need_a_valid_key(headers):
    register_station("garden")
    for response in (client.get("/station/ping", headers=headers),
                     client.post("/station/measurements", json=VALUES, headers=headers)):
        assert response.status_code == 401
        assert response.headers["www-authenticate"] == "ApiKey"


def test_valid_key_sends_measurement_with_station_name():
    key = register_station("garden")
    response = client.post("/station/measurements", json=VALUES, headers={"X-API-Key": key})
    assert response.status_code == 201
    assert client.get("/measurements").json() == [{"station": "garden", **VALUES}]


def test_each_key_belongs_to_its_station():
    key_a, key_b = register_station("garden"), register_station("roof")
    assert client.get("/station/ping", headers={"X-API-Key": key_a}).json()["station"] == "garden"
    assert client.get("/station/ping", headers={"X-API-Key": key_b}).json()["station"] == "roof"
