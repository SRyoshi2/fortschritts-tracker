"""Authentifizierung via Session-Cookie (signiert mit itsdangerous)."""
import os
import bcrypt
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

# Konfiguration aus Umgebungsvariablen
SECRET_KEY = os.environ.get("SECRET_KEY", "bitte-aendern-unsicherer-standard-key")
APP_USERNAME = os.environ.get("APP_USERNAME", "admin")
APP_PASSWORD_HASH = os.environ.get("APP_PASSWORD_HASH", "")

# Cookie-Einstellungen
COOKIE_NAME = "ft_session"
SESSION_MAX_AGE = 60 * 60 * 24 * 30  # 30 Tage

# Serializer für signierte Cookies
_serializer = URLSafeTimedSerializer(SECRET_KEY)

# Routen die ohne Login erreichbar sein sollen
PUBLIC_PATHS = {"/api/auth/login", "/api/auth/logout", "/api/auth/me", "/health"}


def verify_password(plain: str, hashed: str) -> bool:
    """Prüft ob ein Klartext-Passwort zum gespeicherten Hash passt."""
    if not hashed:
        return False
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def create_session_cookie(username: str) -> str:
    """Erstellt einen signierten Session-Token."""
    return _serializer.dumps(username)


def verify_session_cookie(token: str) -> str | None:
    """
    Prüft einen Session-Token und gibt den Benutzernamen zurück.
    Gibt None zurück wenn der Token ungültig oder abgelaufen ist.
    """
    try:
        username = _serializer.loads(token, max_age=SESSION_MAX_AGE)
        return username
    except (BadSignature, SignatureExpired):
        return None


def get_current_user(request: Request) -> str | None:
    """Gibt den eingeloggten Benutzernamen zurück oder None."""
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None
    return verify_session_cookie(token)


async def auth_middleware(request: Request, call_next):
    """
    Middleware: Schützt alle /api-Routen außer den öffentlichen Auth-Endpunkten.
    Statische Dateien (Frontend) sind immer erreichbar.
    """
    path = request.url.path

    # Öffentliche Pfade und statische Dateien durchlassen
    if path in PUBLIC_PATHS or not path.startswith("/api/"):
        return await call_next(request)

    # Session prüfen
    user = get_current_user(request)
    if not user:
        return JSONResponse(
            status_code=401,
            content={"detail": "Nicht eingeloggt."},
        )

    return await call_next(request)
