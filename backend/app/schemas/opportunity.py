from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class OpportunityBase(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=150,
    )

    description: str = Field(
        min_length=1,
    )

    opportunity_type: str = Field(
        min_length=1,
        max_length=50,
    )

    status: str = Field(
        default="open",
        max_length=20,
    )

    deadline: datetime | None = None


class OpportunityCreate(OpportunityBase):
    pass


class OpportunityUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=150,
    )

    description: str | None = None

    opportunity_type: str | None = Field(
        default=None,
        min_length=1,
        max_length=50,
    )

    status: str | None = Field(
        default=None,
        max_length=20,
    )

    deadline: datetime | None = None


class OpportunityResponse(OpportunityBase):
    id: int
    founder_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)