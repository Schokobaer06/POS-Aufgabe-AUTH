"""Exercise 03 - API keys for machines (header X-API-Key, stored as SHA-256 hash).

Run:  fastapi dev main.py    Test:  pytest -q
"""

import hashlib  # noqa: F401  (needed for TODO 1)
import secrets
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, status  # noqa: F401
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

KEY_PREFIX = "wx_"  # visible prefix: leaked keys are easy to find (e.g. by GitHub secret scanning)

STATIONS: dict[str, str] = {}  # SHA-256 hash of the key -> station name
MEASUREMENTS: list[dict] = []

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)  # auto_error=False: we answer 401 ourselves


def new_api_key() -> str:
    return KEY_PREFIX + secrets.token_urlsafe(32)  # 256 bits of randomness


def hash_key(api_key: str) -> str:
    """A fast hash is fine here: the key is long and random, so it cannot be guessed (unlike passwords)."""
    # TODO 1: return the SHA-256 hex digest of the key (hashlib.sha256(...).hexdigest())
    return hashlib.sha256(api_key.encode()).hexdigest()
    return api_key  # currently the key is stored in plaintext!


def register_station(name: str) -> str:
    """Creates a key, stores only its hash and returns the key ONCE."""
    api_key = new_api_key()
    STATIONS[hash_key(api_key)] = name
    return api_key


def get_station(api_key: Annotated[str | None, Depends(api_key_header)]) -> str:
    """Dependency: returns the station name or answers 401."""
    # TODO 2: look up hash_key(api_key) in STATIONS.
    #         Missing key, wrong prefix or unknown key -> HTTPException 401
    #         with headers={"WWW-Authenticate": "ApiKey"}.

    if STATIONS.get(hash_key(api_key or "")) is None or not api_key or not api_key.startswith(KEY_PREFIX):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    return STATIONS[hash_key(api_key or "")]

CurrentStation = Annotated[str, Depends(get_station)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    demo_key = register_station("roof")
    print(f"\n  Demo key for station 'roof':  {demo_key}\n")  # shown only once, like on GitHub
    yield


app = FastAPI(title="03 · Weather Station", description="Stations send measurements with an API key.",
              lifespan=lifespan)


class MeasurementIn(BaseModel):
    temperature: float = Field(ge=-60, le=60)
    humidity: float = Field(ge=0, le=100)


@app.get("/measurements")
def list_measurements():
    """Public: everyone may read the weather."""
    return MEASUREMENTS


# TODO 3: every route of this router needs a valid station key -> dependencies=[...]
station_router = APIRouter(prefix="/station", tags=["station"], dependencies=[Depends(get_station)])


@station_router.get("/ping")
def ping(station: CurrentStation):
    return {"station": station, "status": "ok"}


@station_router.post("/measurements", status_code=status.HTTP_201_CREATED)
def add_measurement(data: MeasurementIn, station: CurrentStation):
    measurement = {"station": station, **data.model_dump()}
    MEASUREMENTS.append(measurement)
    return measurement


app.include_router(station_router)
