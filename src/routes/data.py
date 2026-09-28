import os
from typing import Annotated

import aiofiles
from fastapi import APIRouter, Depends, File, UploadFile, status
from fastapi.responses import JSONResponse

from controllers import DataController, ProjectController
from helpers.config import Settings, get_settings

data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
)


@data_router.post("/upload/{project_id}")
async def upload_data(
    project_id: str,
    file: Annotated[UploadFile, File()],
    app_settings: Annotated[Settings, Depends(get_settings)],
):
    # Here you can handle the uploaded file and project_id as needed
    # For example, you can save the file to a specific location or process it
    is_valid, message = DataController().validate_uploaded_file(file)
    if not is_valid:
        return JSONResponse(
            {"error": message.value},
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    project_dir_path = ProjectController().get_project_path(project_id)
    file_path = os.path.join(project_dir_path, file.filename)

    ## Chinking
    chunk_size = app_settings.FILE_DEFAULT_CHUNK_SIZE
    async with aiofiles.open(file_path, "wb") as f:
        while chunk := await file.read(chunk_size):
            await f.write(chunk)

    return {
        "project_id": project_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "app_name": app_settings.APP_NAME,
        "app_version": app_settings.APP_VERSION,
        "signal": "File uploaded successfully",
    }
