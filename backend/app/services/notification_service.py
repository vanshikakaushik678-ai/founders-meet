from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.schemas.notification import NotificationCreate


def create_notification(
    db: Session,
    notification_data: NotificationCreate,
) -> Notification:
    notification = Notification(**notification_data.model_dump())

    db.add(notification)
    db.commit()
    db.refresh(notification)

    return notification


def get_notification_by_id(
    db: Session,
    notification_id: int,
) -> Notification | None:
    return db.scalar(
        select(Notification).where(Notification.id == notification_id)
    )


def list_user_notifications(
    db: Session,
    user_id: int,
    unread_only: bool = False,
    skip: int = 0,
    limit: int = 20,
) -> list[Notification]:
    query = select(Notification).where(Notification.user_id == user_id)

    if unread_only:
        query = query.where(Notification.is_read.is_(False))

    return list(
        db.scalars(
            query.order_by(Notification.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )


def update_notification_read_status(
    db: Session,
    notification: Notification,
    is_read: bool,
) -> Notification:
    notification.is_read = is_read

    db.commit()
    db.refresh(notification)

    return notification


def delete_notification(
    db: Session,
    notification: Notification,
) -> None:
    db.delete(notification)
    db.commit()
