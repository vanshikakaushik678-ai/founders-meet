from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConversationCreate(BaseModel):
    participant_ids: list[int] = Field(
        min_length=1,
    )


class ConversationParticipantResponse(BaseModel):
    id: int
    conversation_id: int
    user_id: int
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConversationResponse(BaseModel):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConversationDetailResponse(ConversationResponse):
    participants: list[ConversationParticipantResponse] = Field(
        default_factory=list
    )