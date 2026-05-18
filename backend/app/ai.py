import json
import os

import httpx
from pydantic import ValidationError

from app.config import OPENROUTER_API_URL, OPENROUTER_DEFAULT_MODEL
from app.models import BoardData, ChatMessage, StructuredAiResponse


class OpenRouterConfigError(RuntimeError):
    pass


class OpenRouterResponseError(RuntimeError):
    pass


def get_openrouter_api_key() -> str:
    api_key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPENROUTER_KEY")
    if not api_key:
        raise OpenRouterConfigError("OPENROUTER_API_KEY is not configured.")
    return api_key


def get_openrouter_model() -> str:
    return os.environ.get("OPENROUTER_MODEL", OPENROUTER_DEFAULT_MODEL)


def post_chat_completion(
    messages: list[dict[str, str]],
    *,
    client: httpx.Client | None = None,
    model: str | None = None,
    response_format: dict | None = None,
) -> str:
    close_client = client is None
    http_client = client or httpx.Client(timeout=30)
    payload = {
        "model": model or get_openrouter_model(),
        "messages": messages,
    }

    if response_format:
        payload["response_format"] = response_format

    try:
        response = http_client.post(
            OPENROUTER_API_URL,
            headers={
                "Authorization": f"Bearer {get_openrouter_api_key()}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:8000",
                "X-Title": "Project Management MVP",
            },
            json=payload,
        )
        response.raise_for_status()
        data = response.json()
    finally:
        if close_client:
            http_client.close()

    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise OpenRouterResponseError("OpenRouter response did not include content.") from exc

    if not isinstance(content, str) or not content.strip():
        raise OpenRouterResponseError("OpenRouter response content was empty.")

    return content.strip()


def ask_openrouter(
    prompt: str,
    *,
    client: httpx.Client | None = None,
    model: str | None = None,
) -> str:
    return post_chat_completion(
        [{"role": "user", "content": prompt}],
        client=client,
        model=model,
    )


def run_connectivity_check(client: httpx.Client | None = None) -> str:
    return ask_openrouter(
        "What is 2+2? Reply with only the number.",
        client=client,
    )


def build_board_chat_messages(
    board: BoardData,
    user_message: str,
    history: list[ChatMessage],
) -> list[dict[str, str]]:
    messages = [
        {
            "role": "system",
            "content": (
                "You are an assistant for a local Kanban board. "
                "Reply with JSON matching the provided schema. "
                "Always include a concise user-facing message. "
                "Set board_json to null when no board update is needed. "
                "When you change the board, set board_json to a string containing "
                "the complete updated board JSON."
            ),
        }
    ]
    messages.extend(
        {"role": item.role, "content": item.content}
        for item in history
    )
    messages.append(
        {
            "role": "user",
            "content": (
                "Current board JSON:\n"
                f"{json.dumps(board.model_dump(), indent=2)}\n\n"
                f"User request:\n{user_message}"
            ),
        }
    )
    return messages


def board_response_format() -> dict:
    return {
        "type": "json_schema",
        "json_schema": {
            "name": "kanban_board_response",
            "strict": True,
            "schema": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "message": {"type": "string"},
                    "board_json": {
                        "anyOf": [{"type": "string"}, {"type": "null"}]
                    },
                },
                "required": ["message", "board_json"],
            },
        },
    }


def ask_openrouter_for_board_update(
    board: BoardData,
    user_message: str,
    history: list[ChatMessage],
    *,
    client: httpx.Client | None = None,
) -> StructuredAiResponse:
    content = post_chat_completion(
        build_board_chat_messages(board, user_message, history),
        client=client,
        response_format=board_response_format(),
    )

    try:
        data = json.loads(content)
        message = data["message"]
        board_json = data.get("board_json")
        board_data = data.get("board")
        board = None
        if board_json is not None:
            board = BoardData.model_validate_json(board_json)
        elif board_data is not None:
            board = BoardData.model_validate(board_data)
        return StructuredAiResponse(message=message, board=board)
    except (json.JSONDecodeError, KeyError, TypeError, ValidationError) as exc:
        raise OpenRouterResponseError("OpenRouter structured response was invalid.") from exc
