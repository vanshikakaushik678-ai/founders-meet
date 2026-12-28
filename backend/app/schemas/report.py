from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class ReportCreate(BaseModel):
    reported_user_id: int | None = Field(
        default=None,
        gt=0,
    )

    reported_business_id: int | None = Field(
        default=None,
        gt=0,
    )

    reason: str = Field(
        min_length=1,
        max_length=100,
    )

    description: str | None = None

    @model_validator(mode="after")
    def validate_report_target(self):

        if (
            self.reported_user_id is None
            and self.reported_business_id is None
        ):
            raise ValueError(
                "Either reported_user_id or "
                "reported_business_id is required"
            )

        if (
            self.reported_user_id is not None
            and self.reported_business_id is not None
        ):
            raise ValueError(
                "A report can target either a user "
                "or a business, not both"
            )

        return self


class ReportStatusUpdate(BaseModel):
    status: str = Field(
        min_length=1,
        max_length=20,
    )


class ReportResponse(BaseModel):
    id: int
    reporter_id: int
    reported_user_id: int | None = None
    reported_business_id: int | None = None
    reason: str
    description: str | None = None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)