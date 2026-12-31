from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.report import Report
from app.schemas.report import ReportCreate


def get_report_by_id(
    db: Session,
    report_id: int,
) -> Report | None:
    return db.scalar(
        select(Report).where(Report.id == report_id)
    )


def get_pending_report(
    db: Session,
    reporter_id: int,
    report_data: ReportCreate,
) -> Report | None:
    return db.scalar(
        select(Report)
        .where(
            Report.reporter_id == reporter_id,
            Report.reported_user_id == report_data.reported_user_id,
            Report.reported_business_id == report_data.reported_business_id,
            Report.status == "pending",
        )
        .limit(1)
    )


def create_report(
    db: Session,
    reporter_id: int,
    report_data: ReportCreate,
) -> Report:
    report = Report(
        reporter_id=reporter_id,
        **report_data.model_dump(),
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    return report


def list_user_reports(
    db: Session,
    reporter_id: int,
    skip: int = 0,
    limit: int = 20,
) -> list[Report]:
    return list(
        db.scalars(
            select(Report)
            .where(Report.reporter_id == reporter_id)
            .order_by(Report.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )


def list_reports(
    db: Session,
    report_status: str | None = None,
    skip: int = 0,
    limit: int = 20,
) -> list[Report]:
    query = select(Report)

    if report_status:
        query = query.where(Report.status == report_status)

    return list(
        db.scalars(
            query.order_by(Report.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )


def update_report_status(
    db: Session,
    report: Report,
    new_status: str,
) -> Report:
    report.status = new_status

    db.commit()
    db.refresh(report)

    return report
