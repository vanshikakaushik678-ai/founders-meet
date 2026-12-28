from datetime import datetime

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), default="founder")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    founder_profile = relationship(
        "Founder", back_populates="user", uselist=False
    )

    sent_connections = relationship(
        "Connection",
        foreign_keys="Connection.sender_id",
        back_populates="sender",
    )

    received_connections = relationship(
        "Connection",
        foreign_keys="Connection.receiver_id",
        back_populates="receiver",
    )

    notifications = relationship("Notification", back_populates="user")
    messages = relationship("Message", back_populates="sender")

    conversation_memberships = relationship(
        "ConversationParticipant", back_populates="user"
    )

    applications = relationship("Application", back_populates="applicant")

    reports_filed = relationship(
        "Report",
        foreign_keys="Report.reporter_id",
        back_populates="reporter",
    )

    reports_about = relationship(
        "Report",
        foreign_keys="Report.reported_user_id",
        back_populates="reported_user",
    )