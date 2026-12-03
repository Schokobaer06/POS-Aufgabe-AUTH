import pytest
from fastapi.testclient import TestClient

from main import USERS, app

client = TestClient(app)
PASSWORD = "correct-horse-battery"


@pytest.fixture(autouse=True)
def empty_db():
    USERS.clear()


def register(username="pixelqueen", password=PASSWORD):
    return client.post("/register", json={"username": username, "password": password})


def test_register_stores_argon2id_hash_not_plaintext():
    assert register().status_code == 201
    stored = USERS["pixelqueen"]
    assert PASSWORD not in stored
    assert stored.startswith("$argon2id$")


def test_same_password_gives_different_hashes():
    register("pixelqueen")
    register("noobmaster")
    assert USERS["pixelqueen"] != USERS["noobmaster"], "each hash needs its own random salt"


def test_duplicate_username_is_rejected():
    register()
    assert register().status_code == 409


def test_login_with_correct_password():
    register()
    response = client.post("/login", json={"username": "pixelqueen", "password": PASSWORD})
    assert response.status_code == 200


def test_wrong_password_and_unknown_user_look_the_same():
    register()
    wrong = client.post("/login", json={"username": "pixelqueen", "password": "wrong-password"})
    unknown = client.post("/login", json={"username": "ghost", "password": PASSWORD})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json(), "do not reveal which usernames exist"
