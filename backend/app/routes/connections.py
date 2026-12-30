from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.user import User
from app.schemas.connection import (
    ConnectionCreate,
    ConnectionResponse,
    ConnectionStatusUpdate,
)
from app.schemas.notification import NotificationCreate
from app.services.connection_service import (
    create_connection,
    delete_connection,
    get_connection_between,
    get_connection_by_id,
    list_accepted_connections,
    list_received_requests,
    list_sent_requests,
    update_connection_status,
)
from app.services.notification_service import create_notification
from app.services.user_service import get_public_user

router = APIRouter(
    prefix="/api/v1/connections",
    tags=["Connections"],
)


@router.post(
    "/",
    response_model=ConnectionResponse,
    status_code=status.HTTP_201_CREATED,
)
def send_connection_request(
    connection_data: ConnectionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if connection_data.receiver_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot connect with yourself",
        )

    if get_public_user(db, connection_data.receiver_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if get_connection_between(
        db, current_user.id, connection_data.receiver_id
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A connection or request already exists",
        )

    try:
        connection = create_connection(db, current_user.id, connection_data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A connection or request already exists",
        )

    create_notification(
        db,
        NotificationCreate(
            user_id=connection.receiver_id,
            title="New connection request",
            message=f"{current_user.full_name} wants to connect with you",
            notification_type="connection_request",
        ),
    )

    return connection


@router.get("/my", response_model=list[ConnectionResponse])
def get_my_connections(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_accepted_connections(
        db, current_user.id, skip=skip, limit=limit
    )


@router.get("/requests", response_model=list[ConnectionResponse])
def get_received_requests(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_received_requests(
        db, current_user.id, skip=skip, limit=limit
    )


@router.get("/sent", response_model=list[ConnectionResponse])
def get_sent_requests(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_sent_requests(
        db, current_user.id, skip=skip, limit=limit
    )


@router.patch(
    "/{connection_id}/status",
    response_model=ConnectionResponse,
)
def respond_to_request(
    connection_id: int,
    status_data: ConnectionStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    connection = get_connection_by_id(db, connection_id)

    if connection is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Connection not found",
        )

    if connection.receiver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the receiver can respond to this request",
        )

    if status_data.status not in ("accepted", "rejected"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status must be 'accepted' or 'rejected'",
        )

    if connection.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This request has already been answered",
        )

    connection = update_connection_status(db, connection, status_data.status)

    if connection.status == "accepted":
        create_notification(
            db,
            NotificationCreate(
                user_id=connection.sender_id,
                title="Connection request accepted",
                message=f"{current_user.full_name} accepted your request",
                notification_type="connection_accepted",
            ),
        )

    return connection


@router.delete(
    "/{connection_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_connection(
    connection_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    connection = get_connection_by_id(db, connection_id)

    if connection is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Connection not found",
        )

    if current_user.id not in (
        connection.sender_id,
        connection.receiver_id,
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only remove your own connections",
        )

    # Stops a rejected sender from deleting the record and asking again
    if (
        connection.status == "rejected"
        and connection.sender_id == current_user.id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot remove a rejected request",
        )

    delete_connection(db, connection)
