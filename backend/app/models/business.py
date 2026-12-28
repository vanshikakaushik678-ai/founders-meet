from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Business(Base):
    __tablename__ = "businesses"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    founder_id: Mapped[int] = mapped_column(
        ForeignKey("founders.id", ondelete="CASCADE"),
        nullable=False,
    )

    business_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    description: Mapped[str | None] = mapped_column(Text)
    industry: Mapped[str | None] = mapped_column(String(100))
    website: Mapped[str | None] = mapped_column(String(255))
    location: Mapped[str | None] = mapped_column(String(100))
    cin: Mapped[str | None] = mapped_column(String(21), unique=True)
    gstin: Mapped[str | None] = mapped_column(String(15), unique=True)

    founder = relationship("Founder", back_populates="businesses")

    verification = relationship(
        "Verification",
        back_populates="business",
        uselist=False,
    )

    reports = relationship("Report", back_populates="reported_business")