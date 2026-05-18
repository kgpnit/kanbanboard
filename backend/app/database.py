import json
import os
import sqlite3
from pathlib import Path

from app.config import DATABASE_PATH, DEFAULT_BOARD, MVP_USERNAME
from app.models import BoardData


def get_database_path() -> Path:
    return Path(os.environ.get("PM_DATABASE_PATH", str(DATABASE_PATH)))


def connect(database_path: Path | None = None) -> sqlite3.Connection:
    database_path = database_path or get_database_path()
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(database_path: Path | None = None) -> None:
    database_path = database_path or get_database_path()
    database_path.parent.mkdir(parents=True, exist_ok=True)

    with connect(database_path) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              username TEXT NOT NULL UNIQUE,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
              updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS boards (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              user_id INTEGER NOT NULL UNIQUE,
              board_json TEXT NOT NULL,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
              updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
              FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );
            """
        )
        connection.execute(
            "INSERT OR IGNORE INTO users (username) VALUES (?)",
            (MVP_USERNAME,),
        )
        user_id = connection.execute(
            "SELECT id FROM users WHERE username = ?",
            (MVP_USERNAME,),
        ).fetchone()["id"]
        connection.execute(
            "INSERT OR IGNORE INTO boards (user_id, board_json) VALUES (?, ?)",
            (user_id, serialize_board(BoardData.model_validate(DEFAULT_BOARD))),
        )


def serialize_board(board: BoardData) -> str:
    return json.dumps(board.model_dump(), separators=(",", ":"))


def read_board(
    username: str = MVP_USERNAME,
    database_path: Path | None = None,
) -> BoardData:
    database_path = database_path or get_database_path()
    initialize_database(database_path)

    with connect(database_path) as connection:
        row = connection.execute(
            """
            SELECT boards.board_json
            FROM boards
            JOIN users ON users.id = boards.user_id
            WHERE users.username = ?
            """,
            (username,),
        ).fetchone()

    if row is None:
        return BoardData.model_validate(DEFAULT_BOARD)

    return BoardData.model_validate_json(row["board_json"])


def save_board(
    board: BoardData,
    username: str = MVP_USERNAME,
    database_path: Path | None = None,
) -> BoardData:
    database_path = database_path or get_database_path()
    initialize_database(database_path)

    with connect(database_path) as connection:
        user_id = connection.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,),
        ).fetchone()["id"]
        connection.execute(
            """
            UPDATE boards
            SET board_json = ?, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
            """,
            (serialize_board(board), user_id),
        )

    return read_board(username, database_path)
