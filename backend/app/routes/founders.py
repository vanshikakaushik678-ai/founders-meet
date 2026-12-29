
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.user import User
from app.schemas.founder import (
    FounderCreate,
    FounderResponse,
    FounderUpdate,
)
from app.services.founder_service import (
    create_founder,
    get_founder_by_id,
    get_founder_by_user_id,
    list_founders,
    update_founder,
)

router = APIRouter(
    prefix="/api/v1/founders",
    tags=["Founders"],
)


@router.post(
    "/",
    response_model=FounderResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_founder_profile(
    founder_data: FounderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_founder(db, current_user, founder_data)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )


@router.get(
    "/me",
    response_model=FounderResponse,
)
def get_my_founder_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    founder = get_founder_by_user_id(db, current_user.id)

    if founder is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Founder profile not found",
        )

    return founder


@router.patch(
    "/me",
    response_model=FounderResponse,
)
def update_my_founder_profile(
    founder_data: FounderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    founder = get_founder_by_user_id(db, current_user.id)

    if founder is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Founder profile not found",
        )

    return update_founder(db, founder, founder_data)


@router.get(
    "/{founder_id}",
    response_model=FounderResponse,
)
def get_public_founder_profile(
    founder_id: int,
    db: Session = Depends(get_db),
):
    founder = get_founder_by_id(db, founder_id)

    if founder is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Founder profile not found",
        )

    return founder


@router.get(
    "/",
    response_model=list[FounderResponse],
)
def get_all_founders(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return list_founders(db, skip=skip, limit=limit)
