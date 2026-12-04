# Übung 05 · JWT-Token für die Mixtape-App

⏱ ca. 15 min · Skriptum 1.8, 5.5, 5.7 · Bibliotheken: `pyjwt`, FastAPI `OAuth2PasswordBearer`

> **Mixtape:** Eine Playlist-App mit Web-Frontend und Handy-App. Cookies sind für die Handy-App unpraktisch, also
> bekommt der Client nach dem Login ein **Token**. Der Entwurf liest das Token aber ohne die Signatur zu prüfen. Auf
> [jwt.io](https://jwt.io) kann jeder `"sub": "nico"` in `"sub": "sara"` ändern und Saras Playlists sehen.

## Ziel

Login gibt ein signiertes **JWT** zurück, und eine Dependency prüft bei jeder Anfrage **Signatur und Ablaufzeit**.
Dieses Muster steckt hinter fast jeder modernen API.

```
POST /token  (username, password)      ──►  {"access_token": "eyJhbGci…", "token_type": "bearer"}
GET /playlists
Authorization: Bearer eyJhbGci…         ──►  Signatur ok? exp in der Zukunft? → sub = "nico"
```

Ein JWT besteht aus `header.payload.signature`. Header und Payload sind nur Base64, also **lesbar für alle**. Darum
gehören keine Geheimnisse hinein. Die Signatur beweist nur, dass niemand ohne `SECRET_KEY` den Inhalt geändert hat.

## Aufgaben

| TODO | Was |
| --- | --- |
| 1 | `create_access_token`: Claims `sub`, `iat`, `exp` setzen und mit `jwt.encode` signieren |
| 2 | `get_current_user`: `jwt.decode` **mit** Schlüssel, fester Algorithmus-Liste und `require: ["exp", "sub"]`; Fehler → `401` |
| 3 | Router `/playlists` komplett schützen |

**Achtung bei TODO 2:** `algorithms=[ALGORITHM]` immer fest vorgeben. Sonst könnte ein Angreifer im Token-Header
`"alg": "none"` eintragen (Token ohne Signatur). Die Tests probieren genau das aus.

## Testen

```bash
pytest -q
fastapi dev main.py
```

In Swagger: **Authorize** → `nico` / `bassline-drop-9`. Swagger holt das Token über `/token` und schickt es danach
automatisch mit. Kopiert ein Token nach [jwt.io](https://jwt.io) und schaut euch den Inhalt an.

## In dein Projekt übernehmen

```python
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], session: SessionDep) -> User:
    try:
        claims = jwt.decode(token, SECRET_KEY, algorithms=["HS256"], options={"require": ["exp", "sub"]})
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token", headers={"WWW-Authenticate": "Bearer"})
    user = session.get(User, int(claims["sub"]))      # sub muss ein String sein: str(user.id)
    ...

CurrentUser = Annotated[User, Depends(get_current_user)]
api = APIRouter(prefix="/api", dependencies=[Depends(get_current_user)])
```

- `SECRET_KEY` aus einer Umgebungsvariablen lesen, nie committen. Erzeugen: `python -c "import secrets; print(secrets.token_urlsafe(48))"`
- Kurze Laufzeit (5–15 min). Ein JWT lässt sich nicht einfach widerrufen, es gilt bis `exp`.
  Für lange Sitzungen gibt es Refresh-Tokens (Skriptum 5.6).

## Bonus ★

Gebt `/token` zusätzlich ein Refresh-Token mit (zufälliger String, Hash in einem Dict mit Ablauf 7 Tage). Baut
`POST /token/refresh`: Er tauscht ein gültiges Refresh-Token gegen ein neues Paar und **löscht** das alte (Rotation).
