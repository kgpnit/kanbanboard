import { expect, test, type Page } from "@playwright/test";
import { initialData, type BoardData } from "../src/lib/kanban";

let board: BoardData;

const signIn = async (page: Page) => {
  await page.getByLabel("Username").fill("user");
  await page.getByLabel("Password").fill("password");
  await page.getByRole("button", { name: /sign in/i }).click();
};

test.beforeEach(async ({ page }) => {
  board = structuredClone(initialData);
  await page.route("**/api/board", async (route) => {
    if (route.request().method() === "PUT") {
      board = route.request().postDataJSON() as BoardData;
    }

    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify(board),
    });
  });
  await page.route("**/api/chat", async (route) => {
    const updatedBoard: BoardData = {
      ...board,
      columns: board.columns.map((column) =>
        column.id === "col-backlog"
          ? { ...column, title: "AI Ideas" }
          : column
      ),
      cards: {
        ...board.cards,
        "card-ai": {
          id: "card-ai",
          title: "AI-created card",
          details: "Created from a mocked AI response.",
        },
      },
    };
    updatedBoard.columns[0] = {
      ...updatedBoard.columns[0],
      cardIds: [...updatedBoard.columns[0].cardIds, "card-ai"],
    };
    board = updatedBoard;

    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        message: "I updated the board.",
        board,
        boardUpdated: true,
      }),
    });
  });
});

test("loads the kanban board", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Kanban Studio" })).toBeHidden();
  await signIn(page);
  await expect(page.getByRole("heading", { name: "Kanban Studio" })).toBeVisible();
  await expect(page.locator('[data-testid^="column-"]')).toHaveCount(5);
});

test("rejects invalid login and logs out", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Username").fill("wrong");
  await page.getByLabel("Password").fill("credentials");
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(
    page.getByText("Use username user and password password.")
  ).toBeVisible();

  await signIn(page);
  await page.getByRole("button", { name: /log out/i }).click();
  await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Kanban Studio" })).toBeHidden();
});

test("adds a card to a column", async ({ page }) => {
  await page.goto("/");
  await signIn(page);
  const firstColumn = page.locator('[data-testid^="column-"]').first();
  await firstColumn.getByRole("button", { name: /add a card/i }).click();
  await firstColumn.getByPlaceholder("Card title").fill("Playwright card");
  await firstColumn.getByPlaceholder("Details").fill("Added via e2e.");
  await firstColumn.getByRole("button", { name: /add card/i }).click();
  await expect(firstColumn.getByText("Playwright card")).toBeVisible();
});

test("persists a column rename after refresh", async ({ page }) => {
  await page.goto("/");
  await signIn(page);
  const firstColumn = page.locator('[data-testid^="column-"]').first();
  const titleInput = firstColumn.getByLabel("Column title");

  await titleInput.fill("Persisted");
  await expect.poll(() => board.columns[0].title).toBe("Persisted");

  await page.reload();
  await signIn(page);

  await expect(firstColumn.getByLabel("Column title")).toHaveValue("Persisted");
});

test("moves a card between columns", async ({ page }) => {
  await page.goto("/");
  await signIn(page);
  const card = page.getByTestId("card-card-1");
  const targetColumn = page.getByTestId("column-col-review");
  const cardBox = await card.boundingBox();
  const columnBox = await targetColumn.boundingBox();
  if (!cardBox || !columnBox) {
    throw new Error("Unable to resolve drag coordinates.");
  }

  await page.mouse.move(
    cardBox.x + cardBox.width / 2,
    cardBox.y + cardBox.height / 2
  );
  await page.mouse.down();
  await page.mouse.move(
    columnBox.x + columnBox.width / 2,
    columnBox.y + 120,
    { steps: 12 }
  );
  await page.mouse.up();
  await expect(targetColumn.getByTestId("card-card-1")).toBeVisible();
});

test("updates the board from AI chat", async ({ page }) => {
  await page.goto("/");
  await signIn(page);

  await page.getByLabel("Message the AI assistant").fill("Add an AI card");
  await page.getByRole("button", { name: /send/i }).click();

  await expect(page.getByText("I updated the board.")).toBeVisible();
  await expect(page.getByText("Board updated by AI.")).toBeVisible();
  await expect(page.getByLabel("Column title").first()).toHaveValue("AI Ideas");
  await expect(page.getByText("AI-created card")).toBeVisible();
});
