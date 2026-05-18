from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.ai import (
    OpenRouterConfigError,
    OpenRouterResponseError,
    ask_openrouter_for_board_update,
    run_connectivity_check,
)
from app.database import initialize_database, read_board, save_board
from app.models import BoardData, ChatRequest, ChatResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="Project Management MVP", lifespan=lifespan)

STATIC_DIR = Path(__file__).parent / "static"
INDEX_FILE = STATIC_DIR / "index.html"

app.mount(
    "/_next",
    StaticFiles(directory=STATIC_DIR / "_next", check_dir=False),
    name="next-static",
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "pm-backend"}


@app.get("/api/board", response_model=BoardData)
def get_board() -> BoardData:
    return read_board()


@app.put("/api/board", response_model=BoardData)
def put_board(board: BoardData) -> BoardData:
    return save_board(board)


@app.post("/api/ai/connectivity")
def check_ai_connectivity() -> dict[str, str]:
    try:
        return {"answer": run_connectivity_check()}
    except OpenRouterConfigError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except OpenRouterResponseError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="OpenRouter request failed.") from exc


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    current_board = read_board()

    try:
        ai_response = ask_openrouter_for_board_update(
            current_board,
            request.message,
            request.history,
        )
    except OpenRouterConfigError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except OpenRouterResponseError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="OpenRouter request failed.") from exc

    if ai_response.board is None:
        return ChatResponse(
            message=ai_response.message,
            board=current_board,
            boardUpdated=False,
        )

    saved_board = save_board(ai_response.board)
    return ChatResponse(
        message=ai_response.message,
        board=saved_board,
        boardUpdated=True,
    )


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def index() -> HTMLResponse:
    return HTMLResponse(INDEX_FILE.read_text(encoding="utf-8"))


@app.get("/{file_path:path}", include_in_schema=False, response_model=None)
def static_file(file_path: str):
    if file_path.startswith("api/"):
        raise HTTPException(status_code=404)

    target = (STATIC_DIR / file_path).resolve()
    if target.is_file() and STATIC_DIR.resolve() in target.parents:
        return FileResponse(target)

    return index()
