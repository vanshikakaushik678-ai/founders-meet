from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.sql import func

from app.models.conversation import Conversation
from app.models.message import Message


def get_message_by_id(
    db: Session,
    message_id: int,
) -> Message | None:
    return db.scalar(
        select(Message).where(Message.id == message_id)
    )


def create_message(
    db: Session,
    conversation: Conversation,
    sender_id: int,
    content: str,
) -> Message:
    message = Message(
        conversation_id=conversation.id,
        sender_id=sender_id,
        content=content,
    )

    db.add(message)
    # Moves this chat to the top of the conversation list
    conversation.updated_at = func.now()
    db.commit()
    db.refresh(message)

    return message


def list_conversation_messages(
    db: Session,
    conversation_id: int,
    skip: int = 0,
    limit: int = 20,
) -> list[Message]:
    return list(
        db.scalars(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )


def update_read_status(
    db: Session,
    message: Message,
    is_read: bool,
) -> Message:
    message.is_read = is_read

    db.commit()
    db.refresh(message)

    return message
