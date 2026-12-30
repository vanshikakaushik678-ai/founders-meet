
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.user import User
from app.schemas.business import (
    BusinessCreate,
    BusinessResponse,
    BusinessUpdate,
)
from app.services.business_service import (
    create_business,
    get_business_by_id,
    get_founder_by_user_id,
    list_businesses,
    list_founder_businesses,
    update_business,
)

router = APIRouter(
    prefix="/api/v1/businesses",
    tags=["Businesses"],
)


@router.post(
    "/",
    response_model=BusinessResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_business(
    business_data: BusinessCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    founder = get_founder_by_user_id(db, current_user.id)

    if founder is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Create a founder profile before adding a business",
        )

    try:
        return create_business(db, founder, business_data)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Business could not be created. Check CIN/GSTIN uniqueness.",
        )


@router.get(
    "/",
    response_model=list[BusinessResponse],
)
def get_all_businesses(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return list_businesses(db, skip=skip, limit=limit)


@router.get(
    "/my",
    response_model=list[BusinessResponse],
)
def get_my_businesses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    founder = get_founder_by_user_id(db, current_user.id)

    if founder is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Founder profile not found",
        )

    return list_founder_businesses(db, founder.id)


@router.get(
    "/{business_id}",
    response_model=BusinessResponse,
)
def get_business_details(
    business_id: int,
    db: Session = Depends(get_db),
):
    business = get_business_by_id(db, business_id)

    if business is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business not found",
        )

    return business


@router.patch(
    "/{business_id}",
    response_model=BusinessResponse,
)
def update_business_details(
    business_id: int,
    business_data: BusinessUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    founder = get_founder_by_user_id(db, current_user.id)

    if founder is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Founder profile not found",
        )

    business = get_business_by_id(db, business_id)

    if business is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business not found",
        )

    if business.founder_id != founder.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own businesses",
        )

    try:
        return update_business(db, business, business_data)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Business update failed. Check CIN/GSTIN uniqueness.",
        )
