
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.application import Application
from app.schemas.application import (
    ApplicationCreate,
    ApplicationStatusUpdate,
)


def get_application_by_id(
    db: Session,
    application_id: int,
) -> Application | None:
    return db.scalar(
        select(Application).where(
            Application.id == application_id
        )
    )


def get_existing_application(
    db: Session,
    opportunity_id: int,
    applicant_id: int,
) -> Application | None:
    return db.scalar(
        select(Application).where(
            Application.opportunity_id == opportunity_id,
            Application.applicant_id == applicant_id,
        )
    )


def create_application(
    db: Session,
    applicant_id: int,
    application_data: ApplicationCreate,
) -> Application:
    application = Application(
        opportunity_id=application_data.opportunity_id,
        applicant_id=applicant_id,
        cover_message=application_data.cover_message,
    )

    db.add(application)
    db.commit()
    db.refresh(application)

    return application


def update_application_status(
    db: Session,
    application: Application,
    status_data: ApplicationStatusUpdate,
) -> Application:
    application.status = status_data.status

    db.commit()
    db.refresh(application)

    return application


def delete_application(
    db: Session,
    application: Application,
) -> None:
    db.delete(application)
    db.commit()


def list_applicant_applications(
    db: Session,
    applicant_id: int,
    skip: int = 0,
    limit: int = 20,
) -> list[Application]:
    return list(
        db.scalars(
            select(Application)
            .where(Application.applicant_id == applicant_id)
            .order_by(Application.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )


def list_opportunity_applications(
    db: Session,
    opportunity_id: int,
    skip: int = 0,
    limit: int = 20,
) -> list[Application]:
    return list(
        db.scalars(
            select(Application)
            .where(Application.opportunity_id == opportunity_id)
            .order_by(Application.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )
