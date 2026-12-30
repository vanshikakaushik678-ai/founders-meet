from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status

BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "uploads" / "verification"
MAX_FILE_SIZE = 5 * 1024 * 1024

# File extension -> the first bytes a real file of that type starts with
ALLOWED_TYPES = {
    ".pdf": b"%PDF-",
    ".jpg": b"\xff\xd8\xff",
    ".jpeg": b"\xff\xd8\xff",
    ".png": b"\x89PNG\r\n\x1a\n",
}


def save_upload(file: UploadFile) -> str:
    extension = Path(file.filename or "").suffix.lower()
    content = file.file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="File must be 5 MB or smaller",
        )

    signature = ALLOWED_TYPES.get(extension)

    if signature is None or not content.startswith(signature):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF, JPG and PNG files are allowed",
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    # A random name, so the user's file name is never used on disk
    path = UPLOAD_DIR / f"{uuid4().hex}{extension}"
    path.write_bytes(content)

    return path.relative_to(BASE_DIR).as_posix()
