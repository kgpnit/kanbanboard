import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { KanbanBoard } from "@/components/KanbanBoard";
import { initialData, type BoardData } from "@/lib/kanban";

const getFirstColumn = () => screen.getAllByTestId(/column-/i)[0];

const mockBoardApi = (board: BoardData = initialData) => {
  const fetchMock = vi.fn(async (_input: RequestInfo | URL, init?: RequestInit) => {
    if (String(_input).endsWith("/api/chat")) {
      return Response.json({
        message: "AI updated the board.",
        board: {
          ...board,
          columns: board.columns.map((column) =>
            column.id === "col-backlog"
              ? { ...column, title: "AI Ideas" }
              : column
          ),
        },
        boardUpdated: true,
      });
    }

    if (init?.method === "PUT" && typeof init.body === "string") {
      return Response.json(JSON.parse(init.body));
    }

    return Response.json(board);
  });
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
};

describe("KanbanBoard", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("renders five columns from the backend", async () => {
    mockBoardApi();

    render(<KanbanBoard />);

    await waitFor(() => expect(screen.getAllByTestId(/column-/i)).toHaveLength(5));
    await waitFor(() =>
      expect(screen.queryByText("Loading saved board...")).not.toBeInTheDocument()
    );
  });

  it("renames a column", async () => {
    const fetchMock = mockBoardApi();
    render(<KanbanBoard />);
    const column = getFirstColumn();
    const input = within(column).getByLabelText("Column title");
    await userEvent.clear(input);
    await userEvent.type(input, "New Name");
    expect(input).toHaveValue("New Name");
    await waitFor(() => expect(fetchMock).toHaveBeenCalledWith("/api/board", expect.objectContaining({ method: "PUT" })));
  });

  it("adds and removes a card", async () => {
    const fetchMock = mockBoardApi();
    render(<KanbanBoard />);
    const column = getFirstColumn();
    const addButton = within(column).getByRole("button", {
      name: /add a card/i,
    });
    await userEvent.click(addButton);

    const titleInput = within(column).getByPlaceholderText(/card title/i);
    await userEvent.type(titleInput, "New card");
    const detailsInput = within(column).getByPlaceholderText(/details/i);
    await userEvent.type(detailsInput, "Notes");

    await userEvent.click(within(column).getByRole("button", { name: /add card/i }));

    expect(within(column).getByText("New card")).toBeInTheDocument();

    const deleteButton = within(column).getByRole("button", {
      name: /delete new card/i,
    });
    await userEvent.click(deleteButton);

    expect(within(column).queryByText("New card")).not.toBeInTheDocument();
    await waitFor(() => expect(fetchMock).toHaveBeenCalledWith("/api/board", expect.objectContaining({ method: "PUT" })));
  });

  it("shows a loading state while fetching the board", () => {
    vi.stubGlobal("fetch", vi.fn(() => new Promise(() => undefined)));

    render(<KanbanBoard />);

    expect(screen.getByText("Loading saved board...")).toBeInTheDocument();
  });

  it("shows an error and keeps the default board usable when loading fails", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("network")));

    render(<KanbanBoard />);

    expect(
      await screen.findByText("Could not load the saved board. Using the default board.")
    ).toBeInTheDocument();
    expect(screen.getAllByTestId(/column-/i)).toHaveLength(5);
  });

  it("applies AI board updates from the chat sidebar", async () => {
    mockBoardApi();
    render(<KanbanBoard />);

    await screen.findByRole("heading", { name: "Kanban Studio" });
    await userEvent.type(
      screen.getByLabelText(/message the ai assistant/i),
      "Rename Backlog"
    );
    await userEvent.click(screen.getByRole("button", { name: /send/i }));

    expect(await screen.findByText("AI updated the board.")).toBeInTheDocument();
    expect(screen.getByDisplayValue("AI Ideas")).toBeInTheDocument();
  });
});
