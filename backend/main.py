"""Haupteinstiegspunkt der FastAPI-Anwendung."""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from database import init_db
from routers import goals, settings
from email_service import send_reminder_emails
from auth import (
    auth_middleware, verify_password, create_session_cookie,
    get_current_user, APP_USERNAME, APP_PASSWORD_HASH,
    COOKIE_NAME, SESSION_MAX_AGE,
)

# APScheduler für tägliche E-Mail-Prüfung
scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup- und Shutdown-Lifecycle der Anwendung."""
    await init_db()
    scheduler.add_job(send_reminder_emails, "cron", hour=8, minute=0)
    scheduler.start()
    print("[Scheduler] Tägliche E-Mail-Prüfung um 08:00 Uhr aktiviert.")
    yield
    scheduler.shutdown()


app = FastAPI(
    title="Fortschritts-Tracker API",
    version="1.0.0",
    lifespan=lifespan,
)

# Auth-Middleware registrieren
app.middleware("http")(auth_middleware)

# API-Router einbinden
app.include_router(goals.router)
app.include_router(settings.router)


# ── Öffentlicher Health-Endpunkt (für Docker-Healthcheck) ─────────────────────

@app.get("/health")
async def health():
    return {"status": "ok"}


# ── Auth-Endpunkte ─────────────────────────────────────────────────────────────

@app.post("/api/auth/login")
async def login(request: Request, response: Response):
    """Login mit Benutzername und Passwort – setzt Session-Cookie."""
    data = await request.json()
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if username != APP_USERNAME or not verify_password(password, APP_PASSWORD_HASH):
        return JSONResponse(status_code=401, content={"detail": "Ungültige Anmeldedaten."})

    token = create_session_cookie(username)
    response = JSONResponse(content={"username": username})
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=SESSION_MAX_AGE,
        httponly=True,       # Kein JS-Zugriff (XSS-Schutz)
        samesite="lax",
        secure=False,        # Auf True setzen wenn HTTPS erzwungen wird
    )
    return response


@app.post("/api/auth/logout")
async def logout(response: Response):
    """Löscht das Session-Cookie."""
    response = JSONResponse(content={"detail": "Ausgeloggt."})
    response.delete_cookie(key=COOKIE_NAME)
    return response


@app.get("/api/auth/me")
async def me(request: Request):
    """Gibt den eingeloggten Benutzer zurück oder 401."""
    user = get_current_user(request)
    if not user:
        return JSONResponse(status_code=401, content={"detail": "Nicht eingeloggt."})
    return {"username": user}


# ── Svelte-Frontend ausliefern ─────────────────────────────────────────────────

static_dir = "/app/static"
if os.path.exists(static_dir):
    app.mount("/assets", StaticFiles(directory=f"{static_dir}/assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """Alle nicht-API-Routen an das Svelte-Frontend weiterleiten (SPA-Routing)."""
        return FileResponse(f"{static_dir}/index.html")
