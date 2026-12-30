from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.permissions import get_admin_user
from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.user import User
from app.models.verification import Verification
from app.schemas.notification import NotificationCreate
from app.schemas.verification import (
    VerificationCreate,
    VerificationDocumentResponse,
    VerificationResponse,
    VerificationReview,
)
from app.services.business_service import get_business_by_id
from app.services.notification_service import create_notification
from app.services.verification_service import (
    add_document,
    create_verification,
    get_document_by_id,
    get_verification_by_business_id,
    get_verification_by_id,
    list_pending_verifications,
    resubmit_verification,
    review_verification,
)
from app.utils.file_upload import BASE_DIR, save_upload

router = APIRouter(
    prefix="/api/v1/verification",
    tags=["Verification"],
)


def is_owner(verification: Verification, user: User) -> bool:
    return verification.business.founder.user_id == user.id


@router.post(
    "/",
    response_model=VerificationResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_verification(
    verification_data: VerificationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_business_by_id(db, verification_data.business_id)

    if business is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Business not found",
        )

    if business.founder.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only verify your own business",
        )

    existing = get_verification_by_business_id(db, business.id)

    if existing and existing.status == "rejected":
        return resubmit_verification(db, existing)

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Verification already submitted",
        )

    try:
        return create_verification(db, business.id)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Verification already submitted",
        )


@router.post(
    "/{verification_id}/documents",
    response_model=VerificationDocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_document(
    verification_id: int,
    document_type: str = Form(min_length=1, max_length=50),
    file: UploadFile = File(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    verification = get_verification_by_id(db, verification_id)

    if verification is None or not is_owner(verification, current_user):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Verification not found",
        )

    if verification.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Documents can only be added while pending",
        )

    file_path = save_upload(file)

    return add_document(db, verification.id, document_type, file_path)


@router.get(
    "/business/{business_id}",
    response_model=VerificationResponse,
)
def get_business_verification(
    business_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    verification = get_verification_by_business_id(db, business_id)

    if verification is None or (
        current_user.role != "admin"
        and not is_owner(verification, current_user)
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Verification not found",
        )

    return verification


@router.get("/pending", response_model=list[VerificationResponse])
def get_pending_verifications(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    return list_pending_verifications(db, skip=skip, limit=limit)


@router.get("/documents/{document_id}/file")
def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    document = get_document_by_id(db, document_id)

    if document is None or (
        current_user.role != "admin"
        and not is_owner(document.verification, current_user)
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    path = BASE_DIR / document.file_path

    if not path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found",
        )

    return FileResponse(path, filename=path.name)


@router.patch(
    "/{verification_id}/review",
    response_model=VerificationResponse,
)
def review(
    verification_id: int,
    review_data: VerificationReview,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    verification = get_verification_by_id(db, verification_id)

    if verification is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Verification not found",
        )

    if review_data.status not in ("approved", "rejected"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Status must be 'approved' or 'rejected'",
        )

    if verification.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This verification has already been reviewed",
        )

    if review_data.status == "approved" and not verification.documents:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot approve without any documents",
        )

    verification = review_verification(
        db,
        verification,
        review_data.status,
        review_data.admin_notes,
        admin.id,
    )

    create_notification(
        db,
        NotificationCreate(
            user_id=verification.business.founder.user_id,
            title=f"Verification {verification.status}",
            message=f"Your business verification was {verification.status}",
            notification_type="verification",
        ),
    )

    return verification
