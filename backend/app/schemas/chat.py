from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(
        min_length=5,
        max_length=5000
    )

    conversation_id: int | None = Field(
        default=None,
        gt=0
    )


class SourceResponse(BaseModel):
    file_name: str
    category: str


class ChatResponse(BaseModel):
    conversation_id: int
    answer: str
    sources: list[SourceResponse]
    disclaimer: str
    consultation_suggested: bool = True
