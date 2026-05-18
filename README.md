# Project Management MVP

## Run Locally

Windows:

```powershell
.\scripts\start-windows.ps1
```

Mac:

```bash
./scripts/start-mac.sh
```

Linux:

```bash
./scripts/start-linux.sh
```

The app runs at `http://localhost:8000`. The health endpoint is `http://localhost:8000/api/health`.

The backend board API is available at `http://localhost:8000/api/board`.

Board data is stored in the Docker volume `pm-data`.

OpenRouter connectivity uses `OPENROUTER_API_KEY` from `.env`. You can optionally set `OPENROUTER_MODEL`; otherwise the backend uses its default model.

The backend AI chat API is available at `http://localhost:8000/api/chat`.

## Stop Locally

Use the matching stop script in `scripts/`.

## Backend Tests

```bash
cd backend
uv run pytest
```

## Frontend Tests

```bash
cd frontend
npm run test:unit
npm run test:e2e
```
