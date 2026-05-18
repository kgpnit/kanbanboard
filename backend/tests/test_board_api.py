def test_get_board_returns_seeded_board(client) -> None:
    response = client.get("/api/board")

    assert response.status_code == 200
    body = response.json()
    assert len(body["columns"]) == 5
    assert body["cards"]["card-1"]["title"] == "Align roadmap themes"


def test_put_board_updates_board(client) -> None:
    board = client.get("/api/board").json()
    board["columns"][0]["title"] = "Ideas"

    update_response = client.put("/api/board", json=board)
    read_response = client.get("/api/board")

    assert update_response.status_code == 200
    assert update_response.json()["columns"][0]["title"] == "Ideas"
    assert read_response.json()["columns"][0]["title"] == "Ideas"


def test_put_board_rejects_invalid_card_reference(client) -> None:
    board = client.get("/api/board").json()
    board["columns"][0]["cardIds"].append("missing-card")

    response = client.put("/api/board", json=board)

    assert response.status_code == 422
    assert "Column card IDs must exist in cards." in response.text


def test_put_board_rejects_duplicate_column_ids(client) -> None:
    board = client.get("/api/board").json()
    board["columns"][1]["id"] = board["columns"][0]["id"]

    response = client.put("/api/board", json=board)

    assert response.status_code == 422
    assert "Column IDs must be unique." in response.text
