
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.founder import Founder
from app.schemas.business import BusinessCreate, BusinessUpdate


def get_founder_by_user_id(
    db: Session,
    user_id: int,
) -> Founder | None:
    return db.scalar(
        select(Founder).where(Founder.user_id == user_id)
    )


def get_business_by_id(
    db: Session,
    business_id: int,
) -> Business | None:
    return db.scalar(
        select(Business).where(Business.id == business_id)
    )


def create_business(
    db: Session,
    founder: Founder,
    business_data: BusinessCreate,
) -> Business:
    business = Business(
        founder_id=founder.id,
        business_name=business_data.business_name,
        description=business_data.description,
        industry=business_data.industry,
        website=business_data.website,
        location=business_data.location,
        cin=business_data.cin,
        gstin=business_data.gstin,
    )

    db.add(business)
    db.commit()
    db.refresh(business)

    return business


def update_business(
    db: Session,
    business: Business,
    business_data: BusinessUpdate,
) -> Business:
    update_data = business_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(business, field, value)

    db.commit()
    db.refresh(business)

    return business


def list_businesses(
    db: Session,
    skip: int = 0,
    limit: int = 20,
) -> list[Business]:
    return list(
        db.scalars(
            select(Business)
            .order_by(Business.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )


def list_founder_businesses(
    db: Session,
    founder_id: int,
) -> list[Business]:
    return list(
        db.scalars(
            select(Business)
            .where(Business.founder_id == founder_id)
            .order_by(Business.id.desc())
        ).all()
    )
