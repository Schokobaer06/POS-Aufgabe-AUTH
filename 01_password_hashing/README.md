# Übung 01 · Passwörter sicher speichern

⏱ ca. 10 min · Skriptum 1.3, 4.3 · Bibliothek: `pwdlib` (Argon2id)

> **Gamer-Lobby:** Der Praktikant hat die Registrierung für die Lobby gebaut. Sie funktioniert, aber in der
> „Datenbank“ stehen alle Passwörter im Klartext. Nach einem Leak wären alle Accounts weg, auch bei Steam, Discord & Co.,
> weil viele Leute dasselbe Passwort überall verwenden.

## Ziel

Passwörter nur als **Argon2id-Hash** speichern und beim Login richtig prüfen, ohne zu verraten, welche Benutzernamen es gibt.

## Aufgaben

| TODO | Was |
| --- | --- |
| 1 | `PasswordHash.recommended()` anlegen und einen `DUMMY_HASH` erzeugen |
| 2 | Bei `/register` den Hash speichern, bei `/login` mit `password_hash.verify(...)` prüfen |
| 3 | Unbekannter Benutzer: trotzdem gegen `DUMMY_HASH` prüfen, dann **dieselbe** Antwort (401) wie bei falschem Passwort |

**Warum TODO 3?** Antwortet der Server bei „gibt's nicht“ mit 404 und bei „falsches Passwort“ mit 401, kann ein
Angreifer gültige Benutzernamen sammeln (*User Enumeration*). Berechnet der Server bei unbekannten Benutzern gar keinen
Hash, ist die Antwort messbar schneller. Auch das verrät, welche Namen es gibt.

## Testen

```bash
pytest -q
fastapi dev main.py        # Swagger: http://127.0.0.1:8000/docs
```

Registriert euch in Swagger und lasst euch die Datenbank ausgeben (`print(USERS)`). So sieht ein Hash aus:
`$argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>`. Algorithmus, Kosten und Salt stehen **im** Hash. Darum braucht man
keine eigene Salt-Spalte.

## In dein Projekt übernehmen

```python
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummy-password-for-timing")

user.password_hash = password_hash.hash(plain_password)          # registrieren
ok = password_hash.verify(plain_password, user.password_hash)    # login
```

## Bonus ★

`password_hash.verify_and_update(password, stored)` liefert `(ok, new_hash)`. Ist `new_hash` nicht `None`, wurde der
Hash mit alten Parametern erstellt. Speichert ihn dann neu. So werden alte Hashes beim nächsten Login automatisch stärker.
