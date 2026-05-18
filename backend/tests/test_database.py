import sqlite3

from app.config import MVP_USERNAME
from app.database import initialize_database, read_board, save_board
from app.models import BoardData


def test_initialize_database_creates_tables_and_seeds_user_and_board(tmp_path) -> None:
    database_path = tmp_path / "pm.sqlite"

    initialize_database(database_path)

    with sqlite3.connect(database_path) as connection:
        user = connection.execute("SELECT username FROM users").fetchone()
        board = connection.execute("SELECT board_json FROM boards").fetchone()

    assert user == (MVP_USERNAME,)
    assert board is not None


def test_read_board_returns_default_seed_board(tmp_path) -> None:
    board = read_board(database_path=tmp_path / "pm.sqlite")

    assert len(board.columns) == 5
    assert board.columns[0].title == "Backlog"
    assert board.cards["card-1"].title == "Align roadmap themes"


def test_save_board_persists_updates(tmp_path) -> None:
    database_path = tmp_path / "pm.sqlite"
    board = read_board(database_path=database_path)
    updated = board.model_copy(
        update={
            "columns": [
                column.model_copy(update={"title": "Ideas"})
                if column.id == "col-backlog"
                else column
                for column in board.columns
            ]
        }
    )

    save_board(BoardData.model_validate(updated.model_dump()), database_path=database_path)

    persisted = read_board(database_path=database_path)
    assert persisted.columns[0].title == "Ideas"
