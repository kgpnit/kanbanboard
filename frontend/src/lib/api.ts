import type { BoardData } from "@/lib/kanban";

const BOARD_API_PATH = "/api/board";
const CHAT_API_PATH = "/api/chat";

export type ChatMessage = {
  role: "user" | "assistant";
  content: string;
};

export type ChatResponse = {
  message: string;
  board: BoardData;
  boardUpdated: boolean;
};

const parseBoardResponse = async (response: Response) => {
  if (!response.ok) {
    throw new Error(`Board API request failed with status ${response.status}`);
  }

  return (await response.json()) as BoardData;
};

export const fetchBoard = async () => {
  const response = await fetch(BOARD_API_PATH);
  return parseBoardResponse(response);
};

export const saveBoard = async (board: BoardData) => {
  const response = await fetch(BOARD_API_PATH, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(board),
  });

  return parseBoardResponse(response);
};

export const sendChatMessage = async (
  message: string,
  history: ChatMessage[]
) => {
  const response = await fetch(CHAT_API_PATH, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, history }),
  });

  if (!response.ok) {
    throw new Error(`Chat API request failed with status ${response.status}`);
  }

  return (await response.json()) as ChatResponse;
};
