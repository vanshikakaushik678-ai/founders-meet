from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class VerificationCreate(BaseModel):
    business_id: int = Field(gt=0)


class VerificationReview(BaseModel):
    status: str = Field(
        min_length=1,
        max_length=20,
    )

    admin_notes: str | None = None


class VerificationDocumentCreate(BaseModel):
    document_type: str = Field(
        min_length=1,
        max_length=50,
    )

    file_path: str = Field(
        min_length=1,
        max_length=255,
    )


class VerificationDocumentResponse(BaseModel):
    id: int
    verification_id: int
    document_type: str
    file_path: str
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VerificationResponse(BaseModel):
    id: int
    business_id: int
    status: str
    admin_notes: str | None = None
    reviewed_by: int | None = None
    submitted_at: datetime
    reviewed_at: datetime | None = None

    documents: list[VerificationDocumentResponse] = Field(
        default_factory=list
    )

    model_config = ConfigDict(from_attributes=True)