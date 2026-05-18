# Project Plan

This plan breaks the MVP into small approval points. Complete only one part at a time, check off the finished items, run the listed tests, and stop for user review when a part says approval is required.

## Part 1: Plan

Goal: turn the high-level requirements into an implementation checklist and document the existing frontend before changing app behavior.

Checklist:
- [x] Expand `docs/PLAN.md` into detailed phases with tests and success criteria.
- [x] Create or update `frontend/AGENTS.md` to describe the current frontend structure.
- [x] Confirm the plan with the user before starting Part 2.

Tests:
- [x] Documentation-only review: verify the plan is complete, readable, and matches `AGENTS.md`.
- [x] No code tests are required for this part.

Success criteria:
- [x] The implementation sequence is clear enough for an agent to execute one part at a time.
- [x] The frontend guidance reflects the existing demo app.
- [x] The user has approved the plan before implementation starts.

## Part 2: Scaffolding

Goal: create the backend, Docker, and scripts foundation with a minimal working FastAPI app.

Checklist:
- [x] Create a `backend/` FastAPI app managed with `uv`.
- [x] Add a health endpoint, for example `GET /api/health`, returning a simple JSON response.
- [x] Serve a minimal static HTML page at `/` from FastAPI to prove backend static serving works.
- [x] Add Docker infrastructure that builds and runs the backend locally.
- [x] Add start and stop scripts for Mac, PC, and Linux in `scripts/`.
- [x] Document the local run flow briefly in the root README or another existing project doc if needed.

Tests:
- [x] Backend unit test for the health endpoint.
- [x] Script/manual test: start the container, open `/`, and call `/api/health`.
- [x] Docker build test.

Success criteria:
- [x] A fresh checkout can start the local container with the provided script.
- [x] `/` returns static HTML.
- [x] `/api/health` returns JSON.
- [x] The stop script shuts down the running local container.

## Part 3: Add Frontend

Goal: build the existing Next.js demo as a static site and serve it from FastAPI at `/`.

Checklist:
- [x] Configure the frontend for static export if needed.
- [x] Update the Docker build to install frontend dependencies, build the static frontend, and copy the output into the backend image.
- [x] Replace the temporary static HTML from Part 2 with the built frontend.
- [x] Preserve the existing Kanban demo behavior and visual design.
- [x] Keep frontend-only state in place for this part.

Tests:
- [x] Frontend unit tests.
- [x] Frontend E2E tests for the demo Kanban board.
- [x] Backend/static serving test that verifies `/` returns the built app.
- [x] Docker build and local smoke test.

Success criteria:
- [x] Running the container shows the Kanban board at `/`.
- [x] Existing drag-and-drop, column rename, add card, and delete card behavior still works.
- [x] Static assets load correctly from the FastAPI-served app.

## Part 4: Fake User Sign In

Goal: require a local-only sign in before showing the Kanban board.

Checklist:
- [x] Add a login screen shown before the board.
- [x] Accept only username `user` and password `password`.
- [x] Add logout behavior that returns to the login screen.
- [x] Keep the implementation simple and local to the MVP.
- [x] Avoid adding real authentication infrastructure in this part.

Tests:
- [x] Unit tests for successful and failed login behavior.
- [x] Unit tests for logout behavior.
- [x] E2E test that verifies the board is hidden before login and visible after login.

Success criteria:
- [x] Visiting `/` first shows the login experience.
- [x] Correct dummy credentials show the board.
- [x] Incorrect credentials show a clear error.
- [x] Logout hides the board again.

## Part 5: Database Modeling

Goal: document and get approval for a simple SQLite persistence model before backend persistence work begins.

Recommended approach:
- Use SQLite for local persistence.
- Support future multiple users with a `users` table.
- Support one board per user for the MVP with a `boards` table.
- Store the Kanban board as JSON text in `boards.board_json` to keep the MVP simple while preserving the existing frontend shape.
- Validate the JSON shape in backend application code rather than over-normalizing cards and columns into many tables for the MVP.

Checklist:
- [x] Create a short database design document in `docs/`.
- [x] Define the `users` table.
- [x] Define the `boards` table with a `board_json` field.
- [x] Define timestamps and ownership relationships.
- [x] Document the expected board JSON shape.
- [x] Document how a new database is created and seeded if missing.
- [x] Stop for user approval before implementing database code.

Tests:
- [x] Documentation review only for this part.
- [x] No database code tests until Part 6.

Success criteria:
- [x] The database approach is documented clearly.
- [x] The model supports the MVP and a future multi-user path.
- [x] The user has approved the database approach before backend persistence work starts.

## Part 6: Backend

Goal: add API routes that persist and mutate a user's Kanban board.

Checklist:
- [x] Add SQLite initialization that creates the database if it does not exist.
- [x] Seed the hardcoded MVP user if missing.
- [x] Seed the default board JSON for the user if missing.
- [x] Add API route to read the current user's board.
- [x] Add API route to replace or update the current user's board.
- [x] Add focused validation for board JSON structure.
- [x] Keep user lookup simple and aligned with the dummy login.

Tests:
- [x] Backend unit tests for database initialization.
- [x] Backend unit tests for default user and board seeding.
- [x] API tests for reading the board.
- [x] API tests for updating the board.
- [x] API tests for invalid board payloads.

Success criteria:
- [x] Starting the backend creates the SQLite database when missing.
- [x] The default user can read a default board.
- [x] Board updates persist across backend restarts.
- [x] Invalid board data is rejected with a clear API error.

## Part 7: Frontend + Backend

Goal: make the frontend use backend APIs so the Kanban board persists.

Checklist:
- [x] Add frontend API helpers for reading and saving the board.
- [x] Load the board from the backend after login.
- [x] Save column renames, card moves, card additions, and card deletions through the backend.
- [x] Show simple loading and error states.
- [x] Refresh local board state from successful backend responses.
- [x] Preserve the existing UI design as closely as possible.

Tests:
- [x] Frontend unit tests for API helper behavior.
- [x] Component tests for loading, error, and successful board states.
- [x] E2E tests for login plus persistent board edits.
- [x] Backend API tests still pass.
- [x] Docker/local smoke test verifies persistence across restart.

Success criteria:
- [x] The board is loaded from the backend, not demo-only in-memory data.
- [x] User changes persist after refresh.
- [x] User changes persist after container restart when the database volume/file is retained.
- [x] The app remains usable when an API error occurs.

## Part 8: AI Connectivity

Goal: prove the backend can call OpenRouter with the configured API key.

Checklist:
- [x] Read the OpenRouter API key from `.env`.
- [x] Document the required environment variable name.
- [x] Add a small backend service wrapper for OpenRouter calls.
- [x] Add a test-only or development-only connectivity check using a simple `2+2` prompt.
- [x] Avoid exposing the API key to the frontend.

Tests:
- [x] Unit tests for OpenRouter service request construction with mocked HTTP.
- [x] Unit tests for missing API key behavior.
- [x] Manual connectivity test with the real key when the user requests it.

Success criteria:
- [x] The backend can call OpenRouter from the local environment.
- [x] The API key remains server-side only.
- [x] The simple connectivity prompt returns the expected answer.

## Part 9: AI Board Updates

Goal: have the backend send board context and chat history to the AI and accept structured responses that may update the board.

Checklist:
- [x] Define the structured output schema for AI responses.
- [x] Include the current board JSON, user message, and conversation history in the AI request.
- [x] Require the AI response to include a user-facing message.
- [x] Allow the AI response to optionally include a complete updated board JSON.
- [x] Validate any AI-proposed board JSON before saving it.
- [x] Save valid AI board updates to SQLite.
- [x] Return both the chat response and updated board state to the frontend.

Tests:
- [x] Unit tests for structured output parsing.
- [x] Unit tests for rejecting invalid AI board updates.
- [x] Backend API tests with mocked AI responses that do and do not update the board.
- [x] Persistence tests for accepted AI updates.

Success criteria:
- [x] AI chat requests include the board and conversation context.
- [x] AI responses are parsed through a structured schema.
- [x] Valid AI board updates are saved and returned.
- [x] Invalid AI board updates do not corrupt persisted board data.

## Part 10: AI Chat Sidebar

Goal: add the full AI chat sidebar to the UI and refresh the board when the AI changes it.

Checklist:
- [x] Add a polished sidebar chat UI that fits the existing design.
- [x] Send user messages to the backend AI endpoint.
- [x] Display conversation history in the sidebar.
- [x] Show loading and error states for AI responses.
- [x] Apply returned board updates automatically.
- [x] Refresh the visible Kanban board after AI updates.
- [x] Keep the interaction simple for the MVP.

Tests:
- [x] Frontend unit tests for chat message send and response rendering.
- [x] Component tests for loading and error states.
- [x] E2E test for asking the AI to create, edit, or move cards with mocked backend responses.
- [x] Backend AI tests from Part 9 still pass.

Success criteria:
- [x] A signed-in user can chat with the AI from the sidebar.
- [x] The AI can create, edit, and move cards through structured backend responses.
- [x] The board refreshes automatically when the AI updates it.
- [x] The UI remains consistent with the MVP color scheme and existing frontend style.
