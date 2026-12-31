from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.permissions import get_admin_user
from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.user import User
from app.schemas.report import (
    ReportCreate,
    ReportResponse,
    ReportStatusUpdate,
)
from app.services.business_service import get_business_by_id
from app.services.report_service import (
    create_report,
    get_pending_report,
    get_report_by_id,
    list_reports,
    list_user_reports,
    update_report_status,
)
from app.services.user_service import get_public_user

router = APIRouter(
    prefix="/api/v1/reports",
    tags=["Reports"],
)


@router.post(
    "/",
    response_model=ReportResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_report(
    report_data: ReportCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if report_data.reported_user_id is not None:
        if report_data.reported_user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot report yourself",
            )

        if get_public_user(db, report_data.reported_user_id) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
    else:
        business = get_business_by_id(db, report_data.reported_business_id)

        if business is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Business not found",
            )

        if business.founder.user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot report your own business",
            )

    if get_pending_report(db, current_user.id, report_data):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have a pending report for this",
        )

    return create_report(db, current_user.id, report_data)


@router.get("/my", response_model=list[ReportResponse])
def get_my_reports(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_user_reports(db, current_user.id, skip=skip, limit=limit)


@router.get("/", response_model=list[ReportResponse])
def get_all_reports(
    report_status: str | None = Query(default=None, alias="status"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    return list_reports(db, report_status, skip=skip, limit=limit)


@router.patch("/{report_id}/status", response_model=ReportResponse)
def change_report_status(
    report_id: int,
    status_data: ReportStatusUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    report = get_report_by_id(db, report_id)

    if report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )

    if status_data.status not in ("reviewed", "resolved", "dismissed"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status must be 'reviewed', 'resolved' or 'dismissed'",
        )

    if report.status in ("resolved", "dismissed"):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This report is already closed",
        )

    return update_report_status(db, report, status_data.status)
