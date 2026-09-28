from typing import Annotated

from fastapi import File, UploadFile

from models import ResponseStatus

from .BaseController import BaseController


class DataController(BaseController):
    def __init__(self):
        super().__init__()
        self.size_scale = 1024 * 1024  # 1 MB in bytes

    def validate_uploaded_file(
        self,
        file: Annotated[UploadFile, File()],
    ) -> tuple[bool, ResponseStatus]:
        print(
            f"Validating file: {file.filename}, content type: {file.content_type}, size: {file.size}"
        )
        if file.content_type not in self.app_settings.FILE_ALLOWED_TYPES:
            return False, ResponseStatus.FILE_TYPE_NOT_ALLOWED
        if (
            file.size is not None
            and file.size > self.app_settings.FILE_MAX_SIZE * self.size_scale
        ):
            return False, ResponseStatus.FILE_SIZE_EXCEEDED
        return True, ResponseStatus.FILE_UPLOAD_SUCCESS
