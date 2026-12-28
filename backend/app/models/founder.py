from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Founder(Base):
    __tablename__ = "founders"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    headline: Mapped[str | None] = mapped_column(String(150))
    bio: Mapped[str | None] = mapped_column(Text)
    location: Mapped[str | None] = mapped_column(String(100))
    experience_years: Mapped[int | None] = mapped_column()
    profile_image: Mapped[str | None] = mapped_column(String(255))

    user = relationship("User", back_populates="founder_profile")

    businesses = relationship("Business", back_populates="founder")

    opportunities = relationship("Opportunity", back_populates="founder")