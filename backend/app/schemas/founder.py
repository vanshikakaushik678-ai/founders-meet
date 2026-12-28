from pydantic import BaseModel, ConfigDict, Field


class FounderBase(BaseModel):
    headline: str | None = Field(
        default=None,
        max_length=150,
    )

    bio: str | None = None

    location: str | None = Field(
        default=None,
        max_length=100,
    )

    experience_years: int | None = Field(
        default=None,
        ge=0,
        le=100,
    )

    profile_image: str | None = Field(
        default=None,
        max_length=255,
    )


class FounderCreate(FounderBase):
    user_id: int = Field(gt=0)


class FounderUpdate(BaseModel):
    headline: str | None = Field(
        default=None,
        max_length=150,
    )

    bio: str | None = None

    location: str | None = Field(
        default=None,
        max_length=100,
    )

    experience_years: int | None = Field(
        default=None,
        ge=0,
        le=100,
    )

    profile_image: str | None = Field(
        default=None,
        max_length=255,
    )


class FounderResponse(FounderBase):
    id: int
    user_id: int

    model_config = ConfigDict(from_attributes=True)