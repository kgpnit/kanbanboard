# Backend Overview

## Stack

- FastAPI
- Uvicorn
- Python dependencies managed with `uv`
- Pytest for backend tests

## Current Structure

- `app/main.py`
  - Defines the FastAPI `app`.
  - Serves `GET /api/health`.
  - Serves `GET /api/board` and `PUT /api/board`.
  - Serves the static frontend at `GET /`.
  - Serves exported Next.js assets from `/_next`.
- `app/config.py`
  - Stores MVP constants and default seed board data.
- `app/models.py`
  - Defines Pydantic models for cards, columns, and board validation.
- `app/database.py`
  - Creates and seeds SQLite.
  - Reads and saves the MVP user's board JSON.
- `app/ai.py`
  - Wraps OpenRouter chat completion calls.
  - Reads `OPENROUTER_API_KEY` server-side only.
  - Builds board-aware structured-output requests for AI chat.
- `app/static/index.html`
  - Local fallback HTML in source.
  - Replaced by the exported frontend during the Docker build.
- `tests/`
  - Covers static serving, database initialization, board seeding, and board API behavior.

## Notes

- SQLite stores one board JSON document per user.
- `POST /api/ai/connectivity` runs the simple OpenRouter `2+2` check.
- `POST /api/chat` sends board context and chat history to OpenRouter.
- AI chat responses must include a user-facing message and may include a complete updated board.
- Valid AI board updates are saved to SQLite; invalid AI board updates are rejected.
- Keep OpenRouter secrets server-side only.