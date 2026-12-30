
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.founder import Founder
from app.models.user import User
from app.schemas.founder import FounderCreate, FounderUpdate


def get_founder_by_user_id(
    db: Session,
    user_id: int,
) -> Founder | None:
    return db.scalar(
        select(Founder).where(Founder.user_id == user_id)
    )


def get_founder_by_id(
    db: Session,
    founder_id: int,
) -> Founder | None:
    return db.scalar(
        select(Founder).where(Founder.id == founder_id)
    )


def create_founder(
    db: Session,
    user: User,
    founder_data: FounderCreate,
) -> Founder:
    existing_founder = get_founder_by_user_id(db, user.id)

    if existing_founder:
        raise ValueError("Founder profile already exists")

    founder = Founder(
        user_id=user.id,
        headline=founder_data.headline,
        bio=founder_data.bio,
        location=founder_data.location,
        experience_years=founder_data.experience_years,
        profile_image=founder_data.profile_image,
    )

    db.add(founder)
    db.commit()
    db.refresh(founder)

    return founder


def update_founder(
    db: Session,
    founder: Founder,
    founder_data: FounderUpdate,
) -> Founder:
    update_data = founder_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(founder, field, value)

    db.commit()
    db.refresh(founder)

    return founder


def list_founders(
    db: Session,
    skip: int = 0,
    limit: int = 20,
) -> list[Founder]:
    return list(
        db.scalars(
            select(Founder)
            .order_by(Founder.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )
