from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.sql import func

from app.models.verification import Verification
from app.models.verification_document import VerificationDocument


def get_verification_by_id(
    db: Session,
    verification_id: int,
) -> Verification | None:
    return db.scalar(
        select(Verification).where(Verification.id == verification_id)
    )


def get_verification_by_business_id(
    db: Session,
    business_id: int,
) -> Verification | None:
    return db.scalar(
        select(Verification).where(Verification.business_id == business_id)
    )


def get_document_by_id(
    db: Session,
    document_id: int,
) -> VerificationDocument | None:
    return db.scalar(
        select(VerificationDocument).where(
            VerificationDocument.id == document_id
        )
    )


def create_verification(
    db: Session,
    business_id: int,
) -> Verification:
    verification = Verification(business_id=business_id)

    db.add(verification)
    db.commit()
    db.refresh(verification)

    return verification


def resubmit_verification(
    db: Session,
    verification: Verification,
) -> Verification:
    verification.status = "pending"
    verification.admin_notes = None
    verification.reviewed_by = None
    verification.reviewed_at = None
    verification.submitted_at = func.now()

    db.commit()
    db.refresh(verification)

    return verification


def add_document(
    db: Session,
    verification_id: int,
    document_type: str,
    file_path: str,
) -> VerificationDocument:
    document = VerificationDocument(
        verification_id=verification_id,
        document_type=document_type,
        file_path=file_path,
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


def review_verification(
    db: Session,
    verification: Verification,
    new_status: str,
    admin_notes: str | None,
    admin_id: int,
) -> Verification:
    verification.status = new_status
    verification.admin_notes = admin_notes
    verification.reviewed_by = admin_id
    verification.reviewed_at = func.now()

    if new_status == "approved":
        verification.business.founder.user.is_verified = True

    db.commit()
    db.refresh(verification)

    return verification


def list_pending_verifications(
    db: Session,
    skip: int = 0,
    limit: int = 20,
) -> list[Verification]:
    return list(
        db.scalars(
            select(Verification)
            .where(Verification.status == "pending")
            .order_by(Verification.id)
            .offset(skip)
            .limit(limit)
        ).all()
    )
