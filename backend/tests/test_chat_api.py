from app.ai import OpenRouterResponseError
from app.models import StructuredAiResponse


def test_chat_returns_message_without_board_update(client, monkeypatch) -> None:
    def fake_ai_response(board, user_message, history):
        assert board.columns[0].title == "Backlog"
        assert user_message == "What should I do next?"
        assert history[0].content == "Earlier answer"
        return StructuredAiResponse(message="Keep going.", board=None)

    monkeypatch.setattr("app.main.ask_openrouter_for_board_update", fake_ai_response)

    response = client.post(
        "/api/chat",
        json={
            "message": "What should I do next?",
            "history": [{"role": "assistant", "content": "Earlier answer"}],
        },
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Keep going."
    assert response.json()["boardUpdated"] is False
    assert response.json()["board"]["columns"][0]["title"] == "Backlog"


def test_chat_saves_valid_ai_board_update(client, monkeypatch) -> None:
    def fake_ai_response(board, user_message, history):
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
        return StructuredAiResponse(message="Renamed Backlog to Ideas.", board=updated_board)

    monkeypatch.setattr("app.main.ask_openrouter_for_board_update", fake_ai_response)

    response = client.post("/api/chat", json={"message": "Rename Backlog to Ideas"})
    persisted = client.get("/api/board")

    assert response.status_code == 200
    assert response.json()["boardUpdated"] is True
    assert response.json()["board"]["columns"][0]["title"] == "Ideas"
    assert persisted.json()["columns"][0]["title"] == "Ideas"


def test_chat_rejects_invalid_ai_board_update_without_corrupting_board(
    client,
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        "app.main.ask_openrouter_for_board_update",
        lambda *_args: (_ for _ in ()).throw(
            OpenRouterResponseError("OpenRouter structured response was invalid.")
        ),
    )

    response = client.post("/api/chat", json={"message": "Make a bad update"})
    persisted = client.get("/api/board")

    assert response.status_code == 502
    assert response.json()["detail"] == "OpenRouter structured response was invalid."
    assert persisted.json()["columns"][0]["title"] == "Backlog"
