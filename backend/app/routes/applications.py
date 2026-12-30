
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.user import User
from app.schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatusUpdate,
)
from app.services.application_service import (
    create_application,
    delete_application,
    get_application_by_id,
    get_existing_application,
    list_applicant_applications,
    list_opportunity_applications,
    update_application_status,
)
from app.services.opportunity_service import (
    get_founder_by_user_id,
    get_opportunity_by_id,
)

router = APIRouter(
    prefix="/api/v1/applications",
    tags=["Applications"],
)


@router.post(
    "/",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
def apply_to_opportunity(
    application_data: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    opportunity = get_opportunity_by_id(
        db, application_data.opportunity_id
    )

    if opportunity is None:
        raise HTTPException(
            status_code=404,
            detail="Opportunity not found",
        )

    if opportunity.status != "open":
        raise HTTPException(
            status_code=400,
            detail="This opportunity is not accepting applications",
        )

    founder = get_founder_by_user_id(db, current_user.id)

    if founder is not None and opportunity.founder_id == founder.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot apply to your own opportunity",
        )

    existing_application = get_existing_application(
        db,
        opportunity.id,
        current_user.id,
    )

    if existing_application is not None:
        raise HTTPException(
            status_code=409,
            detail="You have already applied to this opportunity",
        )

    try:
        return create_application(
            db,
            current_user.id,
            application_data,
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="You have already applied to this opportunity",
        )


@router.get(
    "/my",
    response_model=list[ApplicationResponse],
)
def get_my_applications(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_applicant_applications(
        db,
        current_user.id,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/opportunity/{opportunity_id}",
    response_model=list[ApplicationResponse],
)
def get_applications_for_opportunity(
    opportunity_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    founder = get_founder_by_user_id(db, current_user.id)

    if founder is None:
        raise HTTPException(
            status_code=403,
            detail="Founder profile not found",
        )

    opportunity = get_opportunity_by_id(db, opportunity_id)

    if opportunity is None:
        raise HTTPException(
            status_code=404,
            detail="Opportunity not found",
        )

    if opportunity.founder_id != founder.id:
        raise HTTPException(
            status_code=403,
            detail="You can only view applications for your own opportunities",
        )

    return list_opportunity_applications(
        db,
        opportunity.id,
        skip=skip,
        limit=limit,
    )


@router.patch(
    "/{application_id}/status",
    response_model=ApplicationResponse,
)
def update_application_status_details(
    application_id: int,
    status_data: ApplicationStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = get_application_by_id(db, application_id)

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Application not found",
        )

    founder = get_founder_by_user_id(db, current_user.id)

    if founder is None:
        raise HTTPException(
            status_code=403,
            detail="Founder profile not found",
        )

    opportunity = get_opportunity_by_id(
        db, application.opportunity_id
    )

    if opportunity is None or opportunity.founder_id != founder.id:
        raise HTTPException(
            status_code=403,
            detail="You can only update applications for your own opportunities",
        )

    try:
        return update_application_status(
            db,
            application,
            status_data,
        )
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Application status could not be updated",
        )


@router.delete(
    "/{application_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def withdraw_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    application = get_application_by_id(db, application_id)

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Application not found",
        )

    if application.applicant_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can only withdraw your own applications",
        )

    delete_application(db, application)
