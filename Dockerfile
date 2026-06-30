# ── Stage 1: Svelte-Frontend bauen ────────────────────────────────────────────
FROM node:20-alpine AS frontend-builder

WORKDIR /app/frontend
COPY frontend/package.json .
RUN npm install

COPY frontend/ .
RUN npm run build
# Build-Ergebnis liegt in /app/backend/static (outDir in vite.config.js)


# ── Stage 2: Python-Abhängigkeiten ────────────────────────────────────────────
FROM python:3.12-slim AS backend

WORKDIR /app

# Systempakete für SQLite
RUN apt-get update && apt-get install -y --no-install-recommends \
    libsqlite3-dev \
    && rm -rf /var/lib/apt/lists/*

# Python-Abhängigkeiten installieren
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Backend-Code kopieren
COPY backend/ .

# Svelte-Build aus Stage 1 kopieren
COPY --from=frontend-builder /app/backend/static ./static

# Datenverzeichnis erstellen und Datenbankpfad setzen
RUN mkdir -p /data
ENV DB_PATH=/data/tracker.db

EXPOSE 8000

# Uvicorn als ASGI-Server starten
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
