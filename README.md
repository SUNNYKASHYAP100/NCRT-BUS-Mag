# NCRTC BMS

NCRTC BMS (Bus Management System) — fleet management for NCRTC feeder buses.

This repository contains a FastAPI backend and a React + Vite frontend, and includes a `docker-compose.yml` to run the full stack locally.

Quick start (requires Docker and Docker Compose):

```bash
# build and start the stack in detached mode
docker compose up --build -d

# view container status
docker compose ps

# stream logs
docker compose logs -f

# stop and remove containers
docker compose down
```

Service URLs (local):

- Frontend: http://localhost:5173/
- Backend (API): http://localhost:8000/
- Backend health: http://localhost:8000/api/health

Environment variables

The `docker-compose.yml` uses environment variable fallbacks. Defaults are:

- POSTGRES_USER: `ncrtc_bms`
- POSTGRES_PASSWORD: `ncrtc_bms_secret`
- POSTGRES_DB: `ncrtc_bms_db`

If you prefer, create a `.env` file in the repository root to override these values.
