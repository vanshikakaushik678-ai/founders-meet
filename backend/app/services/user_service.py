
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import User
from app.schemas.user import UserUpdate


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.scalar(
        select(User).where(User.id == user_id)
    )


def get_public_user(db: Session, user_id: int) -> User | None:
    return db.scalar(
        select(User).where(
            User.id == user_id,
            User.is_active.is_(True),
        )
    )


def list_users(
    db: Session,
    skip: int = 0,
    limit: int = 50,
) -> list[User]:
    statement = (
        select(User)
        .order_by(User.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(db.scalars(statement).all())


def update_user(
    db: Session,
    user: User,
    user_data: UserUpdate,
) -> User:
    updates = user_data.model_dump(exclude_unset=True)

    if not updates:
        raise ValueError("No fields provided for update")

    if any(value is None for value in updates.values()):
        raise ValueError("Update fields cannot be null")

    if "full_name" in updates:
        full_name = updates["full_name"].strip()

        if len(full_name) < 2:
            raise ValueError("Full name must contain at least 2 characters")

        user.full_name = full_name

    if "email" in updates:
        email = str(updates["email"]).strip().lower()

        existing_user = db.scalar(
            select(User).where(
                User.email == email,
                User.id != user.id,
            )
        )

        if existing_user:
            raise ValueError("This email is already registered")

        user.email = email

    if "password" in updates:
        user.hashed_password = hash_password(updates["password"])

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise ValueError("Unable to update user due to a database conflict")

    return user
