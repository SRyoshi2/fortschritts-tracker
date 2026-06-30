# 🎯 Fortschritts-Tracker

Eine schlanke, selbst gehostete Web-App zum Tracken persönlicher Ziele – mit Checklisten, Anzahl-Trackern und E-Mail-Erinnerungen.

## Features

- **Checklisten-Ziele** – Aufgaben frei definieren und abhaken (z.B. „Lesen", „Meditieren")
- **Anzahl-Tracker** – Tagesziele über einen Zeitraum zählen (z.B. „7× Sport diese Woche")
- **Fortschrittsanzeige** – absolut (5/7) und prozentual (71%) pro Ziel
- **E-Mail-Erinnerungen** – automatische Mail X Tage vor Ablauf mit aktuellem Stand
- **Login** – einfacher passwortgeschützter Zugang
- **Responsive** – funktioniert auf Desktop und Handy
- **Docker-ready** – ein Befehl zum Starten, Port frei wählbar

## Tech Stack

| Bereich | Technologie |
|---|---|
| Backend | Python · FastAPI · SQLite |
| Frontend | Svelte (kompiliert zu Vanilla JS) |
| Deployment | Docker · Docker Compose |
| Auth | bcrypt · signierte Session-Cookies |
| E-Mail | SMTP via APScheduler |

---

## Installation

### Voraussetzungen

- Docker & Docker Compose auf dem Server installiert
- Python 3.8+ (nur für das Setup-Skript, nicht für den Container)

### Schritt 1 – Repository klonen

```bash
git clone https://github.com/DEIN_USERNAME/fortschritts-tracker.git
cd fortschritts-tracker
```

### Schritt 2 – .env erstellen

Das Setup-Skript erstellt die `.env`-Datei mit korrektem Passwort-Hash und allen nötigen Variablen:

```bash
pip3 install bcrypt
python3 setup_env.py
```

Das Skript fragt interaktiv nach:
- **Port** (Standard: `9060`)
- **Benutzername** (Standard: `admin`)
- **Passwort** (wird als bcrypt-Hash gespeichert, nie im Klartext)

### Schritt 3 – Starten

```bash
docker compose up -d --build
```

Die App ist danach unter `http://DEINE-SERVER-IP:PORT` erreichbar.

---

## Konfiguration

Alle Einstellungen in der `.env`-Datei:

```env
APP_PORT=9060          # Port der App
TZ=Europe/Berlin       # Zeitzone für den E-Mail-Scheduler
APP_USERNAME=admin     # Login-Benutzername
APP_PASSWORD_HASH=...  # bcrypt-Hash (automatisch von setup_env.py gesetzt)
SECRET_KEY=...         # Zufälliger Schlüssel für Session-Cookies
```

### Nginx Proxy Manager

Den Proxy-Host auf `http://localhost:PORT` zeigen lassen (Port aus `.env`). SSL kann direkt über Nginx Proxy Manager eingerichtet werden.

### E-Mail-Erinnerungen (optional)

In der App unter **Einstellungen → SMTP** konfigurieren:
- SMTP-Host, Port, Benutzername, Passwort
- Absender- und Empfänger-Adresse
- STARTTLS ein/aus

Erinnerungen werden täglich um 08:00 Uhr geprüft. Pro Ziel kann eingestellt werden, wie viele Tage vor Ablauf die Mail gesendet wird.

---

## Updates

```bash
git pull
docker compose up -d --build
```

Daten bleiben erhalten – die SQLite-Datenbank liegt in einem Docker Volume.

## Lokale Entwicklung (Windows / Mac / Linux)

**Backend:**
```bash
cd backend
python -m venv .venv
.venv/Scripts/activate      # Windows
# source .venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend** (separates Terminal):
```bash
cd frontend
npm install
npm run dev
```

Frontend läuft auf `http://localhost:5173`, API-Anfragen werden automatisch an Port 8000 weitergeleitet.

---

## Datensicherung

Die SQLite-Datenbank liegt im Docker Volume `tracker-data`. Sicherung:

```bash
docker run --rm -v fortschritts-tracker_tracker-data:/data -v $(pwd):/backup alpine \
  tar czf /backup/tracker-backup-$(date +%Y%m%d).tar.gz /data
```

## Lizenz

MIT
