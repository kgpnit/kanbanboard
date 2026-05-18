# Database Model

This document proposes the SQLite persistence model for the MVP. It is documentation only until the user approves Part 5.

## Approach

- Use one local SQLite database file.
- Create the database automatically if it does not exist.
- Keep the MVP simple by storing each board as one JSON document.
- Validate the JSON shape in backend application code before saving.
- Keep a `users` table now so the database can support multiple users later.

## Tables

### `users`

Stores users known to the local app. For the MVP, this table will be seeded with one hardcoded user that matches the fake sign-in flow.

```sql
CREATE TABLE users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT NOT NULL UNIQUE,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

Seed row:

```sql
INSERT INTO users (username)
VALUES ('user');
```

### `boards`

Stores one Kanban board per user for the MVP. The `board_json` field stores the full board document.

```sql
CREATE TABLE boards (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL UNIQUE,
  board_json TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);
```

The `UNIQUE` constraint on `user_id` enforces the MVP rule of one board per user. If the product later supports multiple boards per user, replace that constraint with a board name or project identifier.

## Board JSON Shape

The backend should store the same shape the frontend already uses.

```json
{
  "columns": [
    {
      "id": "col-backlog",
      "title": "Backlog",
      "cardIds": ["card-1", "card-2"]
    }
  ],
  "cards": {
    "card-1": {
      "id": "card-1",
      "title": "Align roadmap themes",
      "details": "Draft quarterly themes with impact statements and metrics."
    }
  }
}
```

Validation rules:

- `columns` is a non-empty array.
- Each column has a string `id`, string `title`, and `cardIds` array.
- `cards` is an object keyed by card ID.
- Each card has a string `id`, string `title`, and string `details`.
- Every `cardIds` entry must exist in `cards`.
- Every card key should match the nested card `id`.
- Column IDs should be unique.
- Card IDs should appear in at most one column.

## Initialization And Seeding

On backend startup or first database access:

1. Open the SQLite database file.
2. Enable foreign keys with `PRAGMA foreign_keys = ON`.
3. Create `users` and `boards` if they do not exist.
4. Insert the MVP user `user` if missing.
5. Insert the default Kanban board JSON for `user` if missing.

The default board JSON should come from a backend seed constant that matches the current frontend demo board.

## Read And Write Flow

Read board:

1. Resolve the current MVP user as `user`.
2. Load that user's `boards.board_json`.
3. Parse and validate the JSON.
4. Return the board document to the frontend.

Save board:

1. Accept a complete board JSON document from the frontend.
2. Validate the document.
3. Serialize it to JSON.
4. Update `boards.board_json` and `updated_at`.
5. Return the saved board document.

## Why JSON Instead Of Normalized Cards And Columns

JSON storage is the best fit for this MVP because:

- The current frontend already edits the full board as one document.
- The app only needs one board per user for now.
- AI updates later can propose a full validated board document.
- The schema stays small while still allowing future multi-user support.

If the product later needs card-level reporting, search, audit history, or multi-board workflows, the JSON document can be migrated into normalized `columns` and `cards` tables.
