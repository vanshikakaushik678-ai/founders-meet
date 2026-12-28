
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.schemas.user import UserCreate


def get_user_by_email(
    db: Session,
    email: str,
) -> User | None:

    normalized_email = email.strip().lower()

    return db.scalar(
        select(User).where(
            User.email == normalized_email
        )
    )


def register_user(
    db: Session,
    user_data: UserCreate,
) -> User:

    email = str(user_data.email).strip().lower()

    existing_user = get_user_by_email(db, email)

    if existing_user:
        raise ValueError("An account with this email already exists")

    new_user = User(
        full_name=user_data.full_name.strip(),
        email=email,
        hashed_password=hash_password(user_data.password),
        role="founder",
        is_active=True,
        is_verified=False,
    )

    db.add(new_user)

    try:
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise ValueError("An account with this email already exists")

    return new_user


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User | None:

    user = get_user_by_email(db, email)

    if user is None:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    if not user.is_active:
        return None

    return user


def generate_user_token(user: User) -> str:
    return create_access_token(user.id)
