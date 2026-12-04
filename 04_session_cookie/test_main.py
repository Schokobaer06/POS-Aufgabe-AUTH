from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from main import CARTS, SESSIONS, app

LENA = {"username": "lena", "password": "hoodie-2026!"}


@pytest.fixture(autouse=True)
def empty_db():
    SESSIONS.clear()
    CARTS.clear()


@pytest.fixture
def client():
    return TestClient(app)  # a fresh "browser" with its own cookie jar per test


def test_cart_needs_login(client):
    assert client.get("/cart").status_code == 401


def test_login_sets_random_httponly_cookie(client):
    response = client.post("/login", json=LENA)
    assert response.status_code == 200
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=lax" in cookie and "max-age=" in cookie
    session_id = client.cookies["session"]
    assert "lena" not in session_id and len(session_id) >= 40
    assert SESSIONS[session_id]["username"] == "lena"


def test_browser_sends_cookie_automatically(client):
    client.post("/login", json=LENA)
    client.post("/cart/hoodie")
    assert client.get("/cart").json() == {"user": "lena", "items": ["hoodie"]}


def test_forged_cookie_is_rejected(client):
    client.cookies.set("session", "lena")
    assert client.get("/cart").status_code == 401


def test_logout_invalidates_session_on_server(client):
    client.post("/login", json=LENA)
    stolen = client.cookies["session"]
    client.post("/logout")
    attacker = TestClient(app)
    attacker.cookies.set("session", stolen)
    assert attacker.get("/cart").status_code == 401


def test_expired_session_is_rejected(client):
    client.post("/login", json=LENA)
    SESSIONS[client.cookies["session"]]["expires"] = datetime.now(UTC) - timedelta(seconds=1)
    assert client.get("/cart").status_code == 401
