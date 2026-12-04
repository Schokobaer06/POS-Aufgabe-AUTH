from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi.testclient import TestClient

from main import ALGORITHM, SECRET_KEY, app

client = TestClient(app, raise_server_exceptions=False)


def get_token(username="nico", password="bassline-drop-9"):
    response = client.post("/token", data={"username": username, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def test_login_returns_a_signed_jwt():
    claims = jwt.decode(get_token(), SECRET_KEY, algorithms=[ALGORITHM])
    assert claims["sub"] == "nico"
    assert claims["exp"] > claims["iat"]


def test_wrong_password_is_401():
    response = client.post("/token", data={"username": "nico", "password": "wrong"})
    assert response.status_code == 401


def test_token_opens_me_and_own_playlists():
    token = get_token()
    assert client.get("/me", headers=bearer(token)).json() == {"username": "nico"}
    assert client.get("/playlists", headers=bearer(token)).json() == ["Lo-Fi to code to"]


@pytest.mark.parametrize("path", ["/me", "/playlists"])
def test_no_token_is_401(path):
    response = client.get(path)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def forge(claims, key="attacker-secret-that-is-long-enough-123", algorithm="HS256"):
    return jwt.encode(claims, key, algorithm=algorithm)


def future():
    return datetime.now(UTC) + timedelta(minutes=5)


@pytest.mark.parametrize("token", [
    "not-a-jwt",
    forge({"sub": "sara", "exp": future()}),                                   # signed with a wrong key
    jwt.encode({"sub": "sara", "exp": future()}, None, algorithm="none"),     # "alg": "none"
    forge({"sub": "sara", "exp": datetime.now(UTC) - timedelta(minutes=1)}, SECRET_KEY),  # expired
    forge({"sub": "sara"}, SECRET_KEY),                                        # no expiry at all
    forge({"sub": "ghost", "exp": future()}, SECRET_KEY),                      # user does not exist
])
def test_bad_tokens_are_401(token):
    response = client.get("/playlists", headers=bearer(token))
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
