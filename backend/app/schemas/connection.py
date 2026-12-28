from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConnectionCreate(BaseModel):
    receiver_id: int = Field(gt=0)


class ConnectionStatusUpdate(BaseModel):
    status: str = Field(
        min_length=1,
        max_length=20,
    )


class ConnectionResponse(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)