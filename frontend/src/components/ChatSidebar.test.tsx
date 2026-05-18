import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ChatSidebar } from "@/components/ChatSidebar";
import { initialData } from "@/lib/kanban";

const setupFetch = (response = { message: "Done.", board: initialData, boardUpdated: false }) => {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    json: async () => response,
  });
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
};

describe("ChatSidebar", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("sends a user message and renders the assistant response", async () => {
    const fetchMock = setupFetch();

    render(<ChatSidebar onBoardUpdate={vi.fn()} />);

    await userEvent.type(
      screen.getByLabelText(/message the ai assistant/i),
      "Add a card"
    );
    await userEvent.click(screen.getByRole("button", { name: /send/i }));

    expect(screen.getByText("Add a card")).toBeInTheDocument();
    expect(await screen.findByText("Done.")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith("/api/chat", expect.any(Object));
  });

  it("shows loading state while waiting for the assistant", async () => {
    vi.stubGlobal("fetch", vi.fn(() => new Promise(() => undefined)));

    render(<ChatSidebar onBoardUpdate={vi.fn()} />);

    await userEvent.type(
      screen.getByLabelText(/message the ai assistant/i),
      "Add a card"
    );
    await userEvent.click(screen.getByRole("button", { name: /send/i }));

    expect(screen.getByText("AI is thinking...")).toBeInTheDocument();
  });

  it("shows an error when the chat request fails", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("network")));

    render(<ChatSidebar onBoardUpdate={vi.fn()} />);

    await userEvent.type(
      screen.getByLabelText(/message the ai assistant/i),
      "Add a card"
    );
    await userEvent.click(screen.getByRole("button", { name: /send/i }));

    expect(
      await screen.findByText("Could not reach the AI assistant.")
    ).toBeInTheDocument();
  });

  it("applies returned board updates", async () => {
    const updatedBoard = {
      ...initialData,
      columns: initialData.columns.map((column) =>
        column.id === "col-backlog" ? { ...column, title: "Ideas" } : column
      ),
    };
    const onBoardUpdate = vi.fn();
    setupFetch({
      message: "Renamed the column.",
      board: updatedBoard,
      boardUpdated: true,
    });

    render(<ChatSidebar onBoardUpdate={onBoardUpdate} />);

    await userEvent.type(
      screen.getByLabelText(/message the ai assistant/i),
      "Rename Backlog"
    );
    await userEvent.click(screen.getByRole("button", { name: /send/i }));

    await waitFor(() => expect(onBoardUpdate).toHaveBeenCalledWith(updatedBoard));
    expect(screen.getByText("Board updated by AI.")).toBeInTheDocument();
  });
});
