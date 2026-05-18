import json

import httpx
import pytest

from app.ai import (
    OpenRouterConfigError,
    OpenRouterResponseError,
    ask_openrouter,
    ask_openrouter_for_board_update,
    run_connectivity_check,
)
from app.config import DEFAULT_BOARD, OPENROUTER_API_URL
from app.models import BoardData, ChatMessage


def test_ask_openrouter_builds_expected_request(monkeypatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_MODEL", "test-model")
    captured_request = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured_request["url"] = str(request.url)
        captured_request["authorization"] = request.headers["Authorization"]
        captured_request["body"] = request.read().decode()
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "4"}}]},
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))

    answer = ask_openrouter("What is 2+2?", client=client)

    assert answer == "4"
    assert captured_request["url"] == OPENROUTER_API_URL
    assert captured_request["authorization"] == "Bearer test-key"
    assert '"model":"test-model"' in captured_request["body"].replace(" ", "")
    assert "What is 2+2?" in captured_request["body"]


def test_ask_openrouter_requires_api_key(monkeypatch) -> None:
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_KEY", raising=False)

    with pytest.raises(OpenRouterConfigError, match="OPENROUTER_API_KEY"):
        run_connectivity_check(client=httpx.Client(transport=httpx.MockTransport(lambda _: None)))


def test_board_update_request_includes_context_and_schema(monkeypatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    board = BoardData.model_validate(DEFAULT_BOARD)
    captured_body = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured_body.update(json.loads(request.read().decode()))
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {"message": "No changes needed.", "board": None}
                            )
                        }
                    }
                ]
            },
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))

    response = ask_openrouter_for_board_update(
        board,
        "What should I do next?",
        [ChatMessage(role="assistant", content="Previous reply")],
        client=client,
    )

    assert response.message == "No changes needed."
    assert response.board is None
    assert captured_body["response_format"]["json_schema"]["name"] == "kanban_board_response"
    assert "Current board JSON" in captured_body["messages"][-1]["content"]
    assert "What should I do next?" in captured_body["messages"][-1]["content"]
    assert captured_body["messages"][1] == {
        "role": "assistant",
        "content": "Previous reply",
    }


def test_board_update_response_accepts_valid_board(monkeypatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    board = BoardData.model_validate(DEFAULT_BOARD)
    updated_board = board.model_copy(
        update={
            "columns": [
                column.model_copy(update={"title": "Ideas"})
                if column.id == "col-backlog"
                else column
                for column in board.columns
            ]
        }
    )

    client = httpx.Client(
        transport=httpx.MockTransport(
            lambda _request: httpx.Response(
                200,
                json={
                    "choices": [
                        {
                            "message": {
                                "content": json.dumps(
                                    {
                                        "message": "I renamed the column.",
                                        "board": updated_board.model_dump(),
                                    }
                                )
                            }
                        }
                    ]
                },
            )
        )
    )

    response = ask_openrouter_for_board_update(board, "Rename backlog", [], client=client)

    assert response.board is not None
    assert response.board.columns[0].title == "Ideas"


def test_board_update_response_rejects_invalid_board(monkeypatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    board = BoardData.model_validate(DEFAULT_BOARD)
    invalid_board = board.model_dump()
    invalid_board["columns"][0]["cardIds"].append("missing-card")

    client = httpx.Client(
        transport=httpx.MockTransport(
            lambda _request: httpx.Response(
                200,
                json={
                    "choices": [
                        {
                            "message": {
                                "content": json.dumps(
                                    {
                                        "message": "I changed the board.",
                                        "board": invalid_board,
                                    }
                                )
                            }
                        }
                    ]
                },
            )
        )
    )

    with pytest.raises(OpenRouterResponseError, match="structured response was invalid"):
        ask_openrouter_for_board_update(board, "Make an invalid update", [], client=client)
