# Übung 04 · Session-Cookie im Merch-Shop

⏱ ca. 15 min · Skriptum 1.4, 1.6 · FastAPI: `Response.set_cookie`, `Cookie()`

> **Merch-Shop der Abschlussklasse:** Hoodies, Sticker, Tassen. Wer eingeloggt ist, hat einen Warenkorb. Der
> erste Entwurf speichert im Cookie einfach den **Benutzernamen**. Öffnet die Entwicklertools (F12 → Application →
> Cookies), ändert `lena` auf `omar`, und schon gehört euch Omars Warenkorb.

## Ziel

Das klassische Login für Web-Apps: Der Server merkt sich die Anmeldung in einem **Session-Store**, der Browser
bekommt nur eine **zufällige Session-ID** als Cookie und schickt sie bei jeder Anfrage automatisch mit.

```
POST /login  ──►  Server: SESSIONS["Xy8…"] = {"username": "lena", "expires": …}
             ◄──  Set-Cookie: session=Xy8…; HttpOnly; SameSite=Lax; Max-Age=1800
GET /cart    ──►  Cookie: session=Xy8…   →  Server schlägt nach: lena
```

## Aufgaben

| TODO | Was |
| --- | --- |
| 1 | `/login`: zufällige Session-ID erzeugen, in `SESSIONS` speichern, Cookie mit `httponly`, `secure`, `samesite`, `max_age` setzen |
| 2 | `get_current_user`: Session-ID nachschlagen, unbekannt oder abgelaufen → `401` |
| 3 | `/logout`: Session im Store löschen |

## Testen

```bash
pytest -q
fastapi dev main.py
```

In Swagger zuerst `/login` mit `lena` / `hoodie-2026!`, dann `/cart`. Swagger läuft im selben Browser, das Cookie geht
also automatisch mit. Schaut euch das Cookie in den Entwicklertools an und versucht, es zu fälschen.

## In dein Projekt übernehmen

```python
def get_current_user(session: Annotated[str | None, Cookie()] = None) -> User: ...   # Cookie heißt "session"
CurrentUser = Annotated[User, Depends(get_current_user)]
shop = APIRouter(prefix="/shop", dependencies=[Depends(get_current_user)])
```

- Session-Store in echt: eine Tabelle `Session(id_hash, user_id, expires)` oder Redis.
- `COOKIE_SECURE = True` sobald die App über HTTPS läuft.
- Sessions passen gut zu Web-Apps auf **derselben** Domain. Für Mobile-Apps und APIs nimmt man meist Tokens (Übung 05).

## Bonus ★

Die Session-ID ist so wertvoll wie ein Passwort. Speichert in `SESSIONS` nur ihren **SHA-256-Hash** (wie die API-Keys
in Übung 03). Wer die Datenbank liest, kann sich dann trotzdem nicht als jemand anderes ausgeben.
