from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.permissions import get_admin_user
from app.dependencies.database import get_db
from app.models.user import User
from app.schemas.admin import AdminStatsResponse, UserStatusUpdate
from app.schemas.user import UserResponse
from app.services.admin_service import (
    get_admin_stats,
    get_user_by_id,
    list_users,
    update_user_active_status,
)

router = APIRouter(
    prefix="/api/v1/admin",
    tags=["Admin"],
)


@router.get("/stats", response_model=AdminStatsResponse)
def get_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    return get_admin_stats(db)


@router.get("/users", response_model=list[UserResponse])
def get_users(
    is_active: bool | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    return list_users(db, is_active, skip=skip, limit=limit)


@router.patch("/users/{user_id}/status", response_model=UserResponse)
def change_user_status(
    user_id: int,
    status_data: UserStatusUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    user = get_user_by_id(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Also stops an admin from locking themselves out
    if user.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin accounts cannot be changed here",
        )

    return update_user_active_status(db, user, status_data.is_active)
