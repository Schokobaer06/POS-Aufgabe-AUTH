import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
LUIGI = ("luigi", "mozzarella-123")


def test_menu_is_public():
    assert client.get("/menu").status_code == 200


@pytest.mark.parametrize("path", ["/kitchen/recipe", "/kitchen/orders", "/kitchen/whoami"])
def test_kitchen_without_login_is_401(path):
    response = client.get(path)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Basic"


@pytest.mark.parametrize("path", ["/kitchen/recipe", "/kitchen/orders"])
def test_wrong_password_is_401(path):
    response = client.get(path, auth=("luigi", "pineapple"))
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Basic"


def test_unknown_user_is_401():
    assert client.get("/kitchen/recipe", auth=("wario", "mozzarella-123")).status_code == 401


@pytest.mark.parametrize("path", ["/kitchen/recipe", "/kitchen/orders"])
def test_chef_gets_in(path):
    assert client.get(path, auth=LUIGI).status_code == 200


def test_whoami_returns_the_chef():
    assert client.get("/kitchen/whoami", auth=("mario", "tomato-sauce-42")).json() == {"chef": "mario"}
