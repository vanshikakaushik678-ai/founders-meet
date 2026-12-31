from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.report import Report
from app.models.user import User
from app.models.verification import Verification


def get_user_by_id(
    db: Session,
    user_id: int,
) -> User | None:
    return db.scalar(
        select(User).where(User.id == user_id)
    )


def list_users(
    db: Session,
    is_active: bool | None = None,
    skip: int = 0,
    limit: int = 20,
) -> list[User]:
    query = select(User)

    if is_active is not None:
        query = query.where(User.is_active.is_(is_active))

    return list(
        db.scalars(
            query.order_by(User.id).offset(skip).limit(limit)
        ).all()
    )


def update_user_active_status(
    db: Session,
    user: User,
    is_active: bool,
) -> User:
    user.is_active = is_active

    db.commit()
    db.refresh(user)

    return user


def get_admin_stats(db: Session) -> dict[str, int]:
    def count(model, *conditions) -> int:
        return db.scalar(
            select(func.count()).select_from(model).where(*conditions)
        )

    return {
        "total_users": count(User),
        "active_users": count(User, User.is_active.is_(True)),
        "total_businesses": count(Business),
        "pending_verifications": count(
            Verification, Verification.status == "pending"
        ),
        "pending_reports": count(Report, Report.status == "pending"),
    }
