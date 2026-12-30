
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.founder import Founder
from app.models.opportunity import Opportunity
from app.schemas.opportunity import OpportunityCreate, OpportunityUpdate


def get_founder_by_user_id(
    db: Session,
    user_id: int,
) -> Founder | None:
    return db.scalar(
        select(Founder).where(Founder.user_id == user_id)
    )


def get_opportunity_by_id(
    db: Session,
    opportunity_id: int,
) -> Opportunity | None:
    return db.scalar(
        select(Opportunity).where(
            Opportunity.id == opportunity_id
        )
    )


def create_opportunity(
    db: Session,
    founder: Founder,
    opportunity_data: OpportunityCreate,
) -> Opportunity:
    opportunity = Opportunity(
        founder_id=founder.id,
        title=opportunity_data.title,
        description=opportunity_data.description,
        opportunity_type=opportunity_data.opportunity_type,
        status=opportunity_data.status,
        deadline=opportunity_data.deadline,
    )

    db.add(opportunity)
    db.commit()
    db.refresh(opportunity)

    return opportunity


def update_opportunity(
    db: Session,
    opportunity: Opportunity,
    opportunity_data: OpportunityUpdate,
) -> Opportunity:
    update_data = opportunity_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(opportunity, field, value)

    db.commit()
    db.refresh(opportunity)

    return opportunity


def delete_opportunity(
    db: Session,
    opportunity: Opportunity,
) -> None:
    db.delete(opportunity)
    db.commit()


def list_opportunities(
    db: Session,
    skip: int = 0,
    limit: int = 20,
) -> list[Opportunity]:
    return list(
        db.scalars(
            select(Opportunity)
            .order_by(Opportunity.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )


def list_founder_opportunities(
    db: Session,
    founder_id: int,
) -> list[Opportunity]:
    return list(
        db.scalars(
            select(Opportunity)
            .where(Opportunity.founder_id == founder_id)
            .order_by(Opportunity.id.desc())
        ).all()
    )
