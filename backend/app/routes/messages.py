from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.conversation import Conversation
from app.models.user import User
from app.schemas.message import (
    MessageCreate,
    MessageReadUpdate,
    MessageResponse,
)
from app.schemas.notification import NotificationCreate
from app.services.connection_service import get_connection_between
from app.services.conversation_service import (
    get_conversation_by_id,
    is_participant,
)
from app.services.messaging_service import (
    create_message,
    get_message_by_id,
    list_conversation_messages,
    update_read_status,
)
from app.services.notification_service import create_notification

router = APIRouter(
    prefix="/api/v1/messages",
    tags=["Messages"],
)


def get_own_conversation(
    db: Session,
    conversation_id: int,
    user_id: int,
) -> Conversation:
    conversation = get_conversation_by_id(db, conversation_id)

    if conversation is None or not is_participant(conversation, user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    return conversation


@router.post(
    "/",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
)
def send_message(
    message_data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conversation = get_own_conversation(
        db, message_data.conversation_id, current_user.id
    )

    content = message_data.content.strip()

    if not content or len(content) > 5000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message must be between 1 and 5000 characters",
        )

    # Removing a connection also stops new messages
    for participant in conversation.participants:
        if participant.user_id == current_user.id:
            continue

        connection = get_connection_between(
            db, current_user.id, participant.user_id
        )

        if connection is None or connection.status != "accepted":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only message your accepted connections",
            )

    message = create_message(db, conversation, current_user.id, content)

    for participant in conversation.participants:
        if participant.user_id != current_user.id:
            create_notification(
                db,
                NotificationCreate(
                    user_id=participant.user_id,
                    title="New message",
                    message=f"{current_user.full_name} sent you a message",
                    notification_type="new_message",
                ),
            )

    return message


@router.get(
    "/conversation/{conversation_id}",
    response_model=list[MessageResponse],
)
def get_messages(
    conversation_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_own_conversation(db, conversation_id, current_user.id)

    return list_conversation_messages(
        db, conversation_id, skip=skip, limit=limit
    )


@router.patch("/{message_id}/read", response_model=MessageResponse)
def mark_message(
    message_id: int,
    read_data: MessageReadUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    message = get_message_by_id(db, message_id)

    if message is None or not is_participant(
        message.conversation, current_user.id
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found",
        )

    if message.sender_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the receiver can change the read status",
        )

    return update_read_status(db, message, read_data.is_read)
