"""
Setup-Skript: Erstellt die .env-Datei mit korrekt escapten Werten.
Aufruf auf dem VPS: python3 setup_env.py

Hintergrund: Docker Compose interpretiert $ in .env-Dateien als Variablen.
Bcrypt-Hashes enthalten mehrere $-Zeichen und müssen als $$ geschrieben werden.
Dieses Skript übernimmt das Escaping automatisch.
"""
import getpass
import os
import secrets
import sys

try:
    import bcrypt
except ImportError:
    print("bcrypt nicht gefunden. Bitte installieren: pip3 install bcrypt")
    sys.exit(1)

print("=== Fortschritts-Tracker: .env Setup ===\n")

# Port
port = input("App-Port [9060]: ").strip() or "9060"

# Benutzername
username = input("Benutzername [admin]: ").strip() or "admin"

# Passwort
while True:
    pwd = getpass.getpass("Passwort: ")
    pwd2 = getpass.getpass("Passwort bestätigen: ")
    if pwd == pwd2:
        break
    print("Passwörter stimmen nicht überein, bitte erneut versuchen.\n")

# Hash generieren
pw_hash = bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()

# WICHTIG: $ als $$ escapen, da Docker Compose $ in .env-Dateien als Variable interpretiert
pw_hash_escaped = pw_hash.replace("$", "$$")

# Geheimschlüssel generieren (enthält keine $-Zeichen)
secret_key = secrets.token_hex(32)

env_content = f"""# Port, unter dem die App erreichbar ist
APP_PORT={port}

# Zeitzone
TZ=Europe/Berlin

# Authentifizierung
# HINWEIS: $$ in APP_PASSWORD_HASH steht für ein einzelnes $ (Docker-Escaping)
APP_USERNAME={username}
APP_PASSWORD_HASH={pw_hash_escaped}
SECRET_KEY={secret_key}
"""

with open(".env", "w") as f:
    f.write(env_content)

print(f"\n✅ .env wurde erfolgreich erstellt!")
print(f"   Benutzername : {username}")
print(f"   Hash-Länge   : {len(pw_hash)} Zeichen (korrekt: 60)")
print(f"\nJetzt starten mit: docker compose up -d --build")
