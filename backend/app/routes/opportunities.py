
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.user import User
from app.schemas.opportunity import (
    OpportunityCreate,
    OpportunityResponse,
    OpportunityUpdate,
)
from app.services.opportunity_service import (
    create_opportunity,
    delete_opportunity,
    get_founder_by_user_id,
    get_opportunity_by_id,
    list_founder_opportunities,
    list_opportunities,
    update_opportunity,
)

router = APIRouter(
    prefix="/api/v1/opportunities",
    tags=["Opportunities"],
)


@router.post(
    "/",
    response_model=OpportunityResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_opportunity(
    opportunity_data: OpportunityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    founder = get_founder_by_user_id(db, current_user.id)

    if founder is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Create a founder profile before adding an opportunity",
        )

    try:
        return create_opportunity(db, founder, opportunity_data)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Opportunity could not be created",
        )


@router.get(
    "/",
    response_model=list[OpportunityResponse],
)
def get_all_opportunities(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return list_opportunities(db, skip=skip, limit=limit)


@router.get(
    "/my",
    response_model=list[OpportunityResponse],
)
def get_my_opportunities(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    founder = get_founder_by_user_id(db, current_user.id)

    if founder is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Founder profile not found",
        )

    return list_founder_opportunities(db, founder.id)


@router.get(
    "/{opportunity_id}",
    response_model=OpportunityResponse,
)
def get_opportunity_details(
    opportunity_id: int,
    db: Session = Depends(get_db),
):
    opportunity = get_opportunity_by_id(db, opportunity_id)

    if opportunity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found",
        )

    return opportunity


@router.patch(
    "/{opportunity_id}",
    response_model=OpportunityResponse,
)
def update_opportunity_details(
    opportunity_id: int,
    opportunity_data: OpportunityUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    founder = get_founder_by_user_id(db, current_user.id)

    if founder is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Founder profile not found",
        )

    opportunity = get_opportunity_by_id(db, opportunity_id)

    if opportunity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found",
        )

    if opportunity.founder_id != founder.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own opportunities",
        )

    try:
        return update_opportunity(db, opportunity, opportunity_data)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Opportunity update failed",
        )


@router.delete(
    "/{opportunity_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_opportunity_details(
    opportunity_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    founder = get_founder_by_user_id(db, current_user.id)

    if founder is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Founder profile not found",
        )

    opportunity = get_opportunity_by_id(db, opportunity_id)

    if opportunity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Opportunity not found",
        )

    if opportunity.founder_id != founder.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own opportunities",
        )

    delete_opportunity(db, opportunity)
