"""Exercise 02 - HTTP Basic authentication and protecting a whole router.

Run:  fastapi dev main.py    Test:  pytest -q
"""

from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummy-password-for-timing")

# username -> password hash (demo users, created at startup)
CHEFS: dict[str, str] = {
    "luigi": password_hash.hash("mozzarella-123"),
    "mario": password_hash.hash("tomato-sauce-42"),
}

basic = HTTPBasic()  # reads the "Authorization: Basic base64(user:password)" header


def get_chef(credentials: Annotated[HTTPBasicCredentials, Depends(basic)]) -> str:
    """Dependency: returns the username or answers 401."""

    if not password_hash.verify(credentials.password, CHEFS.get(credentials.username, DUMMY_HASH)):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    # TODO 1: check the password with password_hash.verify(...).
    #         Unknown user -> verify against DUMMY_HASH (same timing).
    #         On failure: raise HTTPException 401 with headers={"WWW-Authenticate": "Basic"}.
    return credentials.username  # currently ANY password is accepted!


CurrentChef = Annotated[str, Depends(get_chef)]

app = FastAPI(title="02 · Pizzeria Bella Basic", description="The kitchen is for chefs only.")


@app.get("/menu")
def menu():
    """Public: everyone may read the menu."""
    return ["Margherita", "Diavola", "Quattro Formaggi"]


# TODO 2: protect EVERY route of this router at once: APIRouter(..., dependencies=[Depends(get_chef)])
kitchen = APIRouter(prefix="/kitchen", tags=["kitchen"], dependencies=[Depends(get_chef)])


@kitchen.get("/recipe")
def secret_recipe():
    return {"dough": "00 flour, water, salt, yeast", "secret": "48 hours of cold fermentation"}


@kitchen.get("/orders")
def open_orders():
    return [{"table": 4, "pizza": "Diavola"}, {"table": 7, "pizza": "Margherita"}]


@kitchen.get("/whoami")
def whoami(chef: CurrentChef):  # TODO 3: get the chef's name via the CurrentChef dependency
    return {"chef": chef}


app.include_router(kitchen)
