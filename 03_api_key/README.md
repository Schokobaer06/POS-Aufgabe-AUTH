# Übung 03 · API-Keys für die Wetterstation

⏱ ca. 10 min · Skriptum 1.7 · FastAPI: `APIKeyHeader`

> **Wetterstation am Schuldach:** Ein kleiner Mikrocontroller schickt alle 5 Minuten Temperatur und Luftfeuchtigkeit.
> Er kann sich nicht „einloggen“, denn es gibt keinen Menschen und kein Passwortfeld. Er bekommt einen **API-Key**.
> Zurzeit darf aber jeder Messwerte schicken, und die Keys liegen im Klartext in der Datenbank.

## Ziel

Maschinen mit einem langen Zufalls-Key im Header `X-API-Key` anmelden. Auf dem Server liegt nur der **Hash** des Keys.

## Aufgaben

| TODO | Was |
| --- | --- |
| 1 | `hash_key`: SHA-256-Hexdigest zurückgeben |
| 2 | `get_station`: Key prüfen (vorhanden, Präfix `wx_`, Hash bekannt), sonst `401` mit `WWW-Authenticate: ApiKey` |
| 3 | Router `/station` komplett schützen |

**Warum hier SHA-256 und kein Argon2 wie bei Passwörtern?** Ein Passwort wie `Sommer2026!` lässt sich raten, deshalb
macht Argon2 jeden Versuch absichtlich langsam. Ein Key mit 256 Bit Zufall lässt sich nicht raten. Ein schneller Hash
genügt, und der Server kann den Key direkt in der Datenbank nachschlagen.

## Testen

```bash
pytest -q
fastapi dev main.py        # beim Start steht der Demo-Key in der Konsole
```

```bash
curl -X POST http://127.0.0.1:8000/station/measurements \
     -H "X-API-Key: wx_..." -H "Content-Type: application/json" \
     -d "{\"temperature\": 18.5, \"humidity\": 55}"
```

In Swagger: **Authorize** → Key eintragen.

## In dein Projekt übernehmen

```python
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def get_client(api_key: Annotated[str | None, Depends(api_key_header)], session: SessionDep) -> Client:
    client = session.exec(select(Client).where(Client.key_hash == hash_key(api_key or ""))).first()
    if client is None:
        raise HTTPException(401, "Missing or invalid API key", headers={"WWW-Authenticate": "ApiKey"})
    return client
```

- Key **einmal** anzeigen, dann nur noch den Hash speichern (wie GitHub-Tokens).
- Nie in der URL (`?api_key=`) oder im Frontend-Code: URLs landen in Logs, JS-Code kann jeder lesen.

## Bonus ★

Baut `DELETE /station/key`: Die Station widerruft ihren eigenen Key (Hash aus `STATIONS` löschen). Danach liefert
derselbe Key `401`. Das ist der große Vorteil gegenüber einem fest eingebauten Passwort.
