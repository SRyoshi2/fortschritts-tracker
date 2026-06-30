"""
Hilfsskript zum Generieren eines bcrypt-Passwort-Hashes.
Aufruf: python generate_hash.py
Den ausgegebenen Hash in die .env-Datei als APP_PASSWORD_HASH eintragen.
"""
import getpass
import bcrypt

print("=== Fortschritts-Tracker: Passwort-Hash generieren ===\n")
password = getpass.getpass("Neues Passwort eingeben: ")
confirm = getpass.getpass("Passwort bestätigen:     ")

if password != confirm:
    print("\n❌ Passwörter stimmen nicht überein.")
else:
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    print(f"\n✅ Passwort-Hash erfolgreich generiert!\n")
    print(f"In die .env-Datei eintragen:\n")
    print(f"APP_PASSWORD_HASH={hashed}\n")
