"""Exercise 04 - Session-based login with an HttpOnly cookie.

Run:  fastapi dev main.py    Test:  pytest -q
"""

import secrets  # noqa: F401  (needed for TODO 1)
from datetime import UTC, datetime, timedelta  # noqa: F401
from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, FastAPI, HTTPException, Response, status
from pwdlib import PasswordHash
from pydantic import BaseModel

SESSION_COOKIE = "session"
SESSION_MINUTES = 30
COOKIE_SECURE = False  # True in production (cookie only over HTTPS); False so it works on http://127.0.0.1

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummy-password-for-timing")

USERS: dict[str, str] = {
    "lena": password_hash.hash("hoodie-2026!"),
    "omar": password_hash.hash("sticker-pack-7"),
}
SESSIONS: dict[str, dict] = {}  # session id -> {"username": ..., "expires": ...}  (in real apps: DB or Redis)
CARTS: dict[str, list[str]] = {}  # username -> items

app = FastAPI(title="04 · Merch Shop", description="Log in once, the browser sends the session cookie automatically.")


class LoginIn(BaseModel):
    username: str
    password: str


@app.post("/login")
def login(data: LoginIn, response: Response):
    stored = USERS.get(data.username, DUMMY_HASH)
    if not password_hash.verify(data.password, stored) or data.username not in USERS:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong username or password")

    # TODO 1: create a random session id (secrets.token_urlsafe(32)), store it in SESSIONS with
    #         username and expiry (now + SESSION_MINUTES), and send it as cookie with
    #         httponly=True, secure=COOKIE_SECURE, samesite="lax", max_age=SESSION_MINUTES * 60.
    SESSION_ID = secrets.token_urlsafe(32)
    SESSIONS[SESSION_ID] = {
        "username": data.username,
        "expires": datetime.now(UTC) + timedelta(minutes=SESSION_MINUTES),
    }
    response.set_cookie(SESSION_COOKIE, SESSION_ID, httponly=True, secure=COOKIE_SECURE, samesite="lax", max_age=SESSION_MINUTES * 60)
    return {"message": f"Hi {data.username}!"}


def get_current_user(session: Annotated[str | None, Cookie()] = None) -> str:
    """Dependency: reads the cookie named "session" and looks it up in the session store."""
    # TODO 2: look the session id up in SESSIONS. Unknown or expired -> HTTPException 401.
    #         Return the username stored in the session.
    if session is None or session not in SESSIONS or SESSIONS[session]["expires"] < datetime.now(UTC):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Please log in")
    return SESSIONS[session]["username"] 


CurrentUser = Annotated[str, Depends(get_current_user)]


@app.post("/logout")
def logout(response: Response, session: Annotated[str | None, Cookie()] = None):
    # TODO 3: delete the session from SESSIONS (then it is invalid immediately, even if someone copied the cookie)
    response.delete_cookie(SESSION_COOKIE)
    if session in SESSIONS:
        del SESSIONS[session]
    return {"message": "Bye!"}


@app.get("/products")
def products():
    return ["hoodie", "sticker-pack", "mug", "cap"]


# Already protected: every cart route needs a logged-in user
cart = APIRouter(prefix="/cart", tags=["cart"], dependencies=[Depends(get_current_user)])


@cart.get("")
def show_cart(user: CurrentUser):
    return {"user": user, "items": CARTS.get(user, [])}


@cart.post("/{item}", status_code=status.HTTP_201_CREATED)
def add_to_cart(item: str, user: CurrentUser):
    CARTS.setdefault(user, []).append(item)
    return {"user": user, "items": CARTS[user]}


app.include_router(cart)
