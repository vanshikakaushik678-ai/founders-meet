from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.conversation_participant import ConversationParticipant


def get_conversation_by_id(
    db: Session,
    conversation_id: int,
) -> Conversation | None:
    return db.scalar(
        select(Conversation).where(Conversation.id == conversation_id)
    )


def is_participant(
    conversation: Conversation,
    user_id: int,
) -> bool:
    return any(p.user_id == user_id for p in conversation.participants)


def get_conversation_between(
    db: Session,
    first_user_id: int,
    second_user_id: int,
) -> Conversation | None:
    second_user_conversations = select(
        ConversationParticipant.conversation_id
    ).where(ConversationParticipant.user_id == second_user_id)

    return db.scalar(
        select(Conversation)
        .join(ConversationParticipant)
        .where(
            ConversationParticipant.user_id == first_user_id,
            Conversation.id.in_(second_user_conversations),
        )
        .limit(1)
    )


def create_conversation(
    db: Session,
    first_user_id: int,
    second_user_id: int,
) -> Conversation:
    conversation = Conversation(
        participants=[
            ConversationParticipant(user_id=first_user_id),
            ConversationParticipant(user_id=second_user_id),
        ]
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def list_user_conversations(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20,
) -> list[Conversation]:
    return list(
        db.scalars(
            select(Conversation)
            .join(ConversationParticipant)
            .where(ConversationParticipant.user_id == user_id)
            .order_by(Conversation.updated_at.desc(), Conversation.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )
