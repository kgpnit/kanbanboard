# Frontend Overview

## Stack

- Next.js 16 App Router
- React 19
- TypeScript
- Tailwind CSS v4 through `@tailwindcss/postcss`
- Drag and drop with `@dnd-kit`
- Unit tests with Vitest and Testing Library
- E2E tests with Playwright

## Entry Points

- App shell: `src/app/layout.tsx`
- Home route: `src/app/page.tsx`
- Global styles: `src/app/globals.css`

## UI Components

- `src/components/KanbanBoard.tsx`
  - Owns the current in-memory board state from `initialData`.
  - Handles drag and drop, column rename, card creation, and card deletion.
  - Uses `DndContext` and `DragOverlay`.
- `src/components/KanbanColumn.tsx`
  - Renders a fixed board column, its title, cards, and the new-card form.
- `src/components/KanbanCard.tsx`
  - Renders a sortable card with title, details, and delete behavior.
- `src/components/KanbanCardPreview.tsx`
  - Renders the visual card preview used while dragging.
- `src/components/NewCardForm.tsx`
  - Renders the inline form for adding a card.
- `src/components/ChatSidebar.tsx`
  - Renders the AI chat sidebar.
  - Sends messages to `/api/chat`.
  - Applies returned board updates through `KanbanBoard`.

## Data Model And Utilities

- `src/lib/kanban.ts`
  - Defines `Card`, `Column`, and `BoardData`.
  - Exports `initialData` for the demo board.
  - Exports `moveCard` for reordering and moving cards across columns.
  - Exports `createId` for local card IDs.
- `src/lib/api.ts`
  - Reads and saves the board through `/api/board`.
  - Sends chat requests through `/api/chat`.
  - Uses same-origin requests so the static frontend can be served by FastAPI.

## Tests

- Unit and component tests live next to app, component, and library code under `src/`.
- E2E tests live in `tests/`.
- Test setup lives in `src/test/`.
- Use the scripts in `package.json`: `test:unit`, `test:e2e`, and `test:all`.

## Guidance For Future Changes

- Preserve the existing Kanban behavior and visual design as closely as possible.
- Keep changes simple and scoped to the active plan part.
- Do not introduce real authentication in the fake sign-in phase.
- Keep OpenRouter calls on the backend only; never expose the API key to frontend code.
- The current board loads from the backend after sign-in and saves edits to `/api/board`.
- AI chat should always go through backend APIs; the frontend only sends messages and applies returned board JSON.
