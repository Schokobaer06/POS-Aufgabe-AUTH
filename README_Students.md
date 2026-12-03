# Auth-Kurzübungen mit FastAPI

Acht kleine, unabhängige Übungen. Jede zeigt **eine** Methode aus dem Skriptum *FastAPI Auth* an einem Mini-Beispiel
mit **einer** Datei `main.py`. Es gibt keine Datenbank (nur Python-Dicts), also bleibt alles bei der Auth-Methode.
Jede Übung dauert 10–15 Minuten.

| Nr | Methode | Beispiel | ⏱ | Skriptum |
| --- | --- | --- | --- | --- |
| [01](01_password_hashing/) | Passwörter hashen (Argon2id) | Gamer-Lobby | 10 min | 1.3, 4.3 |
| [02](02_basic_auth/) | HTTP Basic + ganzen Router schützen | Pizzeria-Küche | 10 min | 1.5 |
| [03](03_api_key/) | API-Key für Maschinen | Wetterstation | 10 min | 1.7 |
| [04](04_session_cookie/) | Session-Cookie (HttpOnly) | Merch-Shop | 15 min | 1.4, 1.6 |
| [05](05_jwt_bearer/) | JWT-Bearer-Token | Playlist-App | 15 min | 1.8, 5.5 |
| [06](06_roles_scopes/) | Rollen + Scopes (RBAC) | Kino | 15 min | 1.12, 5.7 |
| [07](07_object_level/) | Objekt-Ebene (BOLA/IDOR) | Foto-Cloud | 10 min | 1.12, 2.1 |
| [08](08_totp/) ★ | Zweiter Faktor (TOTP) | Krypto-Wallet | 15 min | 1.10 |

Die Übungen bauen nicht aufeinander auf. 06 verwendet den Token-Teil aus 05 fertig, 07 den Login aus 02.

## Einrichten (einmal)

```bash
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## So arbeitet ihr jede Übung

```bash
cd 03_api_key
pytest -q                 # am Anfang rot: zeigt, was noch fehlt
# README lesen, TODOs in main.py lösen ...
pytest -q                 # grün = fertig
fastapi dev main.py       # ausprobieren: http://127.0.0.1:8000/docs
```

- Jede `main.py` startet schon im Ausgangszustand. Sie ist absichtlich **unsicher**, die TODOs zeigen, wo.
- Die Tests stehen in `test_main.py`. Lest sie ruhig: Sie zeigen, wie ein Angreifer es versuchen würde.
- `pytest` immer **im Ordner der Übung** starten, nicht im Überordner.
- Jede README endet mit **„In dein Projekt übernehmen“**: dem Code-Muster für euer eigenes Projekt.

## Das Muster hinter allen Übungen

Egal welche Methode: In FastAPI ist Authentifizierung immer eine **Dependency**, die den Benutzer liefert oder
`401` wirft. Nur die Zeile, **woher** der Nachweis kommt, ändert sich.

```python
def get_current_user(credentials = Depends(HTTPBasic())): ...                  # 02 Basic
def get_current_user(api_key = Depends(APIKeyHeader(name="X-API-Key"))): ...  # 03 API-Key
def get_current_user(session: Annotated[str | None, Cookie()] = None): ...     # 04 Cookie
def get_current_user(token = Depends(OAuth2PasswordBearer("token"))): ...      # 05 JWT

CurrentUser = Annotated[User, Depends(get_current_user)]

@app.get("/me")                                   # ein Endpunkt
def me(user: CurrentUser): ...

router = APIRouter(prefix="/admin", dependencies=[Depends(get_current_user)])   # ganzer Router
```

## Welche Methode für mein Projekt?

| Situation | Methode |
| --- | --- |
| Web-App, Frontend und API auf derselben Domain | Session-Cookie (04) |
| SPA, Handy-App, mehrere Clients | JWT-Access-Token (05), kurz gültig + Refresh-Token |
| Skript, Server, IoT-Gerät greift auf die API zu | API-Key (03) |
| Internes Tool, schnell abgesichert, nur HTTPS | Basic Auth (02) |
| Unterschiedliche Rechte je Benutzergruppe | Rollen + Scopes (06) |
| Endpunkte mit IDs im Pfad | **immer** Objekt-Prüfung (07) |
| Heikle Konten (Geld, Admin) | zusätzlich TOTP (08) oder Passkeys |
| Passwörter speichern | **immer** Argon2id (01) |
