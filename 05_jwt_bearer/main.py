"""Exercise 05 - JWT access tokens with OAuth2PasswordBearer (PyJWT, HS256).

Run:  fastapi dev main.py    Test:  pytest -q
"""

import os
from datetime import UTC, datetime, timedelta  # noqa: F401  (needed for TODO 1)
from typing import Annotated

import jwt
from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pwdlib import PasswordHash
from pydantic import BaseModel

# The secret signs every token. Never commit a real one: read it from the environment.
SECRET_KEY = os.environ.get("JWT_SECRET", "dev-only-secret-change-me-at-least-32-bytes-long")
ALGORITHM = "HS256"
ACCESS_TOKEN_MINUTES = 15

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummy-password-for-timing")

USERS: dict[str, str] = {
    "nico": password_hash.hash("bassline-drop-9"),
    "sara": password_hash.hash("vinyl-forever-3"),
}
PLAYLISTS: dict[str, list[str]] = {"nico": ["Lo-Fi to code to"], "sara": ["Roadtrip 2026"]}

# tokenUrl: where Swagger's "Authorize" dialog sends username and password
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app = FastAPI(title="05 · Mixtape", description="Log in once, then send 'Authorization: Bearer <token>'.")


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


def create_access_token(username: str, minutes: int = ACCESS_TOKEN_MINUTES) -> str:
    # TODO 1: build the claims {"sub": username, "iat": now, "exp": now + minutes}
    #         (now = datetime.now(UTC)) and return jwt.encode(claims, SECRET_KEY, algorithm=ALGORITHM)
    claims = {
        "sub": username,
        "iat": datetime.now(UTC),
        "exp": datetime.now(UTC) + timedelta(minutes=minutes)
    }
    return jwt.encode(claims, SECRET_KEY, algorithm=ALGORITHM)
    raise NotImplementedError("TODO 1")


@app.post("/token")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]) -> Token:
    """OAuth2 password flow: form fields username + password (that is what Swagger sends)."""
    stored = USERS.get(form.username, DUMMY_HASH)
    if not password_hash.verify(form.password, stored) or form.username not in USERS:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong username or password",
                            headers={"WWW-Authenticate": "Bearer"})
    return Token(access_token=create_access_token(form.username))


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> str:
    """Dependency: checks signature + expiry and returns the username from the 'sub' claim."""
    # TODO 2: decode WITH verification: jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM],
    #         options={"require": ["exp", "sub"]}). Catch jwt.InvalidTokenError -> 401 with
    #         headers={"WWW-Authenticate": "Bearer"}. Also reject users that no longer exist.
    try:
        claims = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options={"require": ["exp", "sub"]})
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if claims["sub"] not in USERS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User does not exist",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return claims["sub"]
    claims = jwt.decode(token, options={"verify_signature": False})  # BAD: anyone can forge a token!
    return claims["sub"]


CurrentUser = Annotated[str, Depends(get_current_user)]


@app.get("/me")
def me(user: CurrentUser):
    return {"username": user}


# TODO 3: protect the whole router with the token dependency
playlists = APIRouter(prefix="/playlists", tags=["playlists"], dependencies=[Depends(get_current_user)])


@playlists.get("")
def my_playlists(user: CurrentUser):
    return PLAYLISTS.get(user, [])


@playlists.post("", status_code=status.HTTP_201_CREATED)
def create_playlist(name: str, user: CurrentUser):
    PLAYLISTS.setdefault(user, []).append(name)
    return PLAYLISTS[user]


app.include_router(playlists)
