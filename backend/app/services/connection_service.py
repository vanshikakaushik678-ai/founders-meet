from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.connection import Connection
from app.schemas.connection import ConnectionCreate


def get_connection_by_id(
    db: Session,
    connection_id: int,
) -> Connection | None:
    return db.scalar(
        select(Connection).where(Connection.id == connection_id)
    )


def get_connection_between(
    db: Session,
    first_user_id: int,
    second_user_id: int,
) -> Connection | None:
    return db.scalar(
        select(Connection).where(
            or_(
                (Connection.sender_id == first_user_id)
                & (Connection.receiver_id == second_user_id),
                (Connection.sender_id == second_user_id)
                & (Connection.receiver_id == first_user_id),
            )
        )
    )


def create_connection(
    db: Session,
    sender_id: int,
    connection_data: ConnectionCreate,
) -> Connection:
    connection = Connection(
        sender_id=sender_id,
        receiver_id=connection_data.receiver_id,
    )

    db.add(connection)
    db.commit()
    db.refresh(connection)

    return connection


def update_connection_status(
    db: Session,
    connection: Connection,
    new_status: str,
) -> Connection:
    connection.status = new_status

    db.commit()
    db.refresh(connection)

    return connection


def delete_connection(
    db: Session,
    connection: Connection,
) -> None:
    db.delete(connection)
    db.commit()


def list_accepted_connections(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20,
) -> list[Connection]:
    return list(
        db.scalars(
            select(Connection)
            .where(
                or_(
                    Connection.sender_id == user_id,
                    Connection.receiver_id == user_id,
                ),
                Connection.status == "accepted",
            )
            .order_by(Connection.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )


def list_received_requests(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20,
) -> list[Connection]:
    return list(
        db.scalars(
            select(Connection)
            .where(
                Connection.receiver_id == user_id,
                Connection.status == "pending",
            )
            .order_by(Connection.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )


def list_sent_requests(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20,
) -> list[Connection]:
    return list(
        db.scalars(
            select(Connection)
            .where(
                Connection.sender_id == user_id,
                Connection.status == "pending",
            )
            .order_by(Connection.id.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )
