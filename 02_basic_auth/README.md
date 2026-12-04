# Übung 02 · HTTP Basic: die Küche absperren

⏱ ca. 10 min · Skriptum 1.5 · FastAPI: `HTTPBasic`, `APIRouter(dependencies=...)`

> **Pizzeria Bella Basic:** Die Speisekarte ist öffentlich, die Küche nicht. Dort liegt das Geheimrezept für den
> Teig. Leider lässt die API zurzeit jeden mit **irgendeinem** Passwort hinein.

## Ziel

Eine **Dependency** schreiben, die Benutzername und Passwort prüft. Damit schützt ihr einen **ganzen Router** auf
einmal, sodass niemand den Schutz bei einem einzelnen Endpunkt vergessen kann.

## So funktioniert Basic Auth

Der Client schickt bei **jeder** Anfrage `Authorization: Basic bHVpZ2k6bW96emFyZWxsYS0xMjM=`.
Das ist nur Base64 von `luigi:mozzarella-123`, **keine** Verschlüsselung. Basic Auth also nur über HTTPS verwenden.
Antwortet der Server mit `401` und `WWW-Authenticate: Basic`, zeigt der Browser von selbst ein Login-Fenster.

## Aufgaben

| TODO | Was |
| --- | --- |
| 1 | `get_chef`: Passwort mit `password_hash.verify` prüfen, sonst `401` mit Header `WWW-Authenticate: Basic` |
| 2 | Den Router `kitchen` komplett schützen: `dependencies=[Depends(get_chef)]` |
| 3 | `/kitchen/whoami` bekommt den Namen über `chef: CurrentChef` |

## Testen

```bash
pytest -q
fastapi dev main.py
```

Öffnet `http://127.0.0.1:8000/kitchen/recipe` direkt im Browser, dann erscheint das Login-Fenster des Browsers.
In Swagger (`/docs`) gibt es oben rechts **Authorize**. Benutzer: `luigi` / `mozzarella-123`.

Mit curl: `curl -u luigi:mozzarella-123 http://127.0.0.1:8000/kitchen/recipe`

## In dein Projekt übernehmen

```python
basic = HTTPBasic()

def get_user(credentials: Annotated[HTTPBasicCredentials, Depends(basic)]) -> User: ...

CurrentUser = Annotated[User, Depends(get_user)]              # einzelner Endpunkt: user: CurrentUser
admin = APIRouter(prefix="/admin", dependencies=[Depends(get_user)])   # ganzer Router
```

Das Muster **Dependency + Router-Schutz** gilt für **jede** Methode in den nächsten Übungen. Nur die Dependency ändert sich.

## Wann Basic Auth?

Für interne Tools, Testsysteme oder einfache Skripte. Für Apps mit vielen Benutzern ist es ungeeignet: Das Passwort geht
bei jeder Anfrage über die Leitung, es gibt kein Logout, und der Server rechnet bei jeder Anfrage einen langsamen Argon2-Hash.
