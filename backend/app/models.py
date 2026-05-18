from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Card(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    details: str


class Column(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    title: str
    cardIds: list[str]


class BoardData(BaseModel):
    model_config = ConfigDict(extra="forbid")

    columns: list[Column]
    cards: dict[str, Card]

    @model_validator(mode="after")
    def validate_board(self) -> "BoardData":
        if not self.columns:
            raise ValueError("Board must include at least one column.")

        column_ids = [column.id for column in self.columns]
        if len(column_ids) != len(set(column_ids)):
            raise ValueError("Column IDs must be unique.")

        for card_id, card in self.cards.items():
            if card.id != card_id:
                raise ValueError("Card keys must match card IDs.")

        seen_card_ids: set[str] = set()
        for column in self.columns:
            for card_id in column.cardIds:
                if card_id not in self.cards:
                    raise ValueError("Column card IDs must exist in cards.")
                if card_id in seen_card_ids:
                    raise ValueError("Card IDs can appear in only one column.")
                seen_card_ids.add(card_id)

        return self


class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str
    history: list[ChatMessage] = Field(default_factory=list)


class StructuredAiResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str
    board: BoardData | None = None


class ChatResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str
    board: BoardData
    boardUpdated: bool
