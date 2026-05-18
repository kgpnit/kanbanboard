import { fetchBoard, saveBoard, sendChatMessage } from "@/lib/api";
import { initialData } from "@/lib/kanban";

describe("board API helpers", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("fetches the board", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => initialData,
    });
    vi.stubGlobal("fetch", fetchMock);

    await expect(fetchBoard()).resolves.toEqual(initialData);
    expect(fetchMock).toHaveBeenCalledWith("/api/board");
  });

  it("saves the board", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => initialData,
    });
    vi.stubGlobal("fetch", fetchMock);

    await expect(saveBoard(initialData)).resolves.toEqual(initialData);
    expect(fetchMock).toHaveBeenCalledWith("/api/board", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(initialData),
    });
  });

  it("throws for failed API responses", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        status: 500,
      })
    );

    await expect(fetchBoard()).rejects.toThrow(
      "Board API request failed with status 500"
    );
  });

  it("sends chat messages with history", async () => {
    const response = {
      message: "Done.",
      board: initialData,
      boardUpdated: false,
    };
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => response,
    });
    vi.stubGlobal("fetch", fetchMock);

    await expect(
      sendChatMessage("Add a card", [{ role: "assistant", content: "Hi" }])
    ).resolves.toEqual(response);
    expect(fetchMock).toHaveBeenCalledWith("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: "Add a card",
        history: [{ role: "assistant", content: "Hi" }],
      }),
    });
  });
});
