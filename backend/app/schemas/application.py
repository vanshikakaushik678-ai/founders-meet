from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ApplicationCreate(BaseModel):
    opportunity_id: int = Field(gt=0)

    cover_message: str | None = None


class ApplicationStatusUpdate(BaseModel):
    status: str = Field(
        min_length=1,
        max_length=20,
    )


class ApplicationResponse(BaseModel):
    id: int
    opportunity_id: int
    applicant_id: int
    cover_message: str | None = None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)