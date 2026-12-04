import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


class FileService:
    def __init__(self) -> None:
        self.directory = Path(settings.upload_directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    async def save_image(self, upload: UploadFile) -> tuple[str, str]:
        if upload.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail="Підтримуються лише зображення JPEG, PNG або WebP",
            )

        suffix = Path(upload.filename or "").suffix.lower()
        if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail="Некоректне розширення файлу",
            )

        unique_name = f"{uuid.uuid4()}{suffix}"
        target = self.directory / unique_name
        size = 0

        try:
            with target.open("xb") as output:
                while chunk := await upload.read(1024 * 1024):
                    size += len(chunk)
                    if size > settings.max_upload_size:
                        raise HTTPException(
                            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                            detail="Розмір файлу перевищує 5 МБ",
                        )
                    output.write(chunk)
        except HTTPException:
            target.unlink(missing_ok=True)
            raise

        relative_url = f"/files/{unique_name}"
        return relative_url, unique_name

    def delete(self, filename: str) -> None:
        target = self.directory / filename
        if target.is_file():
            target.unlink()
