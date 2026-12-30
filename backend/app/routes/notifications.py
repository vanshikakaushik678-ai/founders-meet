from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.notification import Notification
from app.models.user import User
from app.schemas.notification import (
    NotificationReadUpdate,
    NotificationResponse,
)
from app.services.notification_service import (
    delete_notification,
    get_notification_by_id,
    list_user_notifications,
    update_notification_read_status,
)

router = APIRouter(
    prefix="/api/v1/notifications",
    tags=["Notifications"],
)


def get_own_notification(
    db: Session,
    notification_id: int,
    user_id: int,
) -> Notification:
    notification = get_notification_by_id(db, notification_id)

    if notification is None or notification.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )

    return notification


@router.get("/my", response_model=list[NotificationResponse])
def get_my_notifications(
    unread_only: bool = False,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_user_notifications(
        db, current_user.id, unread_only, skip=skip, limit=limit
    )


@router.patch(
    "/{notification_id}/read",
    response_model=NotificationResponse,
)
def mark_notification(
    notification_id: int,
    read_data: NotificationReadUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    notification = get_own_notification(db, notification_id, current_user.id)

    return update_notification_read_status(
        db, notification, read_data.is_read
    )


@router.delete(
    "/{notification_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    notification = get_own_notification(db, notification_id, current_user.id)

    delete_notification(db, notification)
