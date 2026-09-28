import os
import re
from typing import Annotated

from fastapi import File, UploadFile

from models import ResponseStatus

from .BaseController import BaseController
from .ProjectController import ProjectController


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

    def generate_unique_filepath(
        self, original_filename: str, project_id: str
    ) -> tuple[str, str]:
        """Generate a unique filepath by appending a random string to the original filename."""
        random_string = self.generate_random_string()
        project_dir_path = ProjectController().get_project_path(project_id)
        cleaned_filename = self.get_clean_filename(original_filename)

        new_file_path = os.path.join(
            project_dir_path, f"{random_string}_{cleaned_filename}"
        )
        return new_file_path, f"{random_string}_{cleaned_filename}"

    def get_clean_filename(self, filename: str) -> str:
        """Return the filename without any path components."""
        cleaned_filename = re.sub(r"[^\w\-_\.]", "_", filename.strip())
        cleaned_filename = cleaned_filename.replace(" ", "_")
        return cleaned_filename
