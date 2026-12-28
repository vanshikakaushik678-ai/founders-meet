from pydantic import BaseModel, ConfigDict, Field


class BusinessBase(BaseModel):
    business_name: str = Field(
        min_length=1,
        max_length=150,
    )

    description: str | None = None

    industry: str | None = Field(
        default=None,
        max_length=100,
    )

    website: str | None = Field(
        default=None,
        max_length=255,
    )

    location: str | None = Field(
        default=None,
        max_length=100,
    )

    cin: str | None = Field(
        default=None,
        min_length=21,
        max_length=21,
    )

    gstin: str | None = Field(
        default=None,
        min_length=15,
        max_length=15,
    )


class BusinessCreate(BusinessBase):
    founder_id: int = Field(gt=0)


class BusinessUpdate(BaseModel):
    business_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=150,
    )

    description: str | None = None

    industry: str | None = Field(
        default=None,
        max_length=100,
    )

    website: str | None = Field(
        default=None,
        max_length=255,
    )

    location: str | None = Field(
        default=None,
        max_length=100,
    )

    cin: str | None = Field(
        default=None,
        min_length=21,
        max_length=21,
    )

    gstin: str | None = Field(
        default=None,
        min_length=15,
        max_length=15,
    )


class BusinessResponse(BusinessBase):
    id: int
    founder_id: int

    model_config = ConfigDict(from_attributes=True)