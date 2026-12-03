"""Exercise 01 - Store passwords safely (Argon2id with pwdlib).

Run:  fastapi dev main.py    Test:  pytest -q
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from pwdlib import PasswordHash 

# TODO 1: import PasswordHash from pwdlib and create a hasher with PasswordHash.recommended().
#         Also create DUMMY_HASH: the hash of any dummy password (needed for TODO 3).

hasher = PasswordHash.recommended()
DUMMY_HASH = hasher.hash("dummy_password")

app = FastAPI(title="01 · Gamer Lobby", description="Register and log in. Passwords are stored as Argon2id hashes.")

# In-memory "database": username -> password hash (never the password itself!)
USERS: dict[str, str] = {}


class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=10, max_length=128)


class LoginIn(BaseModel):
    username: str
    password: str


@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(data: RegisterIn):
    if data.username in USERS:
        raise HTTPException(status.HTTP_409_CONFLICT, "Username already taken")
    USERS[data.username] = hasher.hash(data.password)  # TODO 2: NEVER store the plaintext - store password_hash.hash(...)
    return {"username": data.username}


@app.post("/login")
def login(data: LoginIn):
    stored = USERS.get(data.username)
    if stored is None:
        # TODO 3: verify the password against DUMMY_HASH anyway (same response time),
        #         and use the SAME status code and message as for a wrong password.
        hasher.verify(data.password, DUMMY_HASH)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong username or password")
    if not hasher.verify(data.password, stored):  # TODO 2: compare with password_hash.verify(password, stored)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong username or password")
    return {"message": f"Welcome back, {data.username}!"}
