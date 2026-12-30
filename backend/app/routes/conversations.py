from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.user import User
from app.schemas.conversation import (
    ConversationCreate,
    ConversationDetailResponse,
)
from app.services.connection_service import get_connection_between
from app.services.conversation_service import (
    create_conversation,
    get_conversation_between,
    get_conversation_by_id,
    is_participant,
    list_user_conversations,
)

router = APIRouter(
    prefix="/api/v1/conversations",
    tags=["Conversations"],
)


@router.post(
    "/",
    response_model=ConversationDetailResponse,
    status_code=status.HTTP_201_CREATED,
)
def start_conversation(
    conversation_data: ConversationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if len(conversation_data.participant_ids) != 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Choose exactly one user to chat with",
        )

    other_user_id = conversation_data.participant_ids[0]

    if other_user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot chat with yourself",
        )

    connection = get_connection_between(db, current_user.id, other_user_id)

    if connection is None or connection.status != "accepted":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only chat with your accepted connections",
        )

    # Return the existing chat instead of creating a duplicate
    existing = get_conversation_between(db, current_user.id, other_user_id)

    if existing:
        return existing

    return create_conversation(db, current_user.id, other_user_id)


@router.get("/my", response_model=list[ConversationDetailResponse])
def get_my_conversations(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_user_conversations(
        db, current_user.id, skip=skip, limit=limit
    )


@router.get(
    "/{conversation_id}",
    response_model=ConversationDetailResponse,
)
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conversation = get_conversation_by_id(db, conversation_id)

    # Same response for missing and private chats, so IDs reveal nothing
    if conversation is None or not is_participant(
        conversation, current_user.id
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    return conversation
