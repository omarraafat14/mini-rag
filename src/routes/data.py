import logging
from typing import Annotated

import aiofiles
from fastapi import APIRouter, Depends, File, UploadFile, status
from fastapi.responses import JSONResponse

from controllers import DataController
from helpers.config import Settings, get_settings

data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
)
logger = logging.getLogger(__name__)


@data_router.post("/upload/{project_id}")
async def upload_data(
    project_id: str,
    file: Annotated[UploadFile, File()],
    app_settings: Annotated[Settings, Depends(get_settings)],
):
    data_controller = DataController()
    is_valid, message = data_controller.validate_uploaded_file(file)
    if not is_valid:
        return JSONResponse(
            {"error": message.value},
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    file_path, file_id = data_controller.generate_unique_filepath(
        file.filename,
        project_id,
    )

    ## Chinking
    chunk_size = app_settings.FILE_DEFAULT_CHUNK_SIZE
    try:
        async with aiofiles.open(file_path, "wb") as f:
            while chunk := await file.read(chunk_size):
                await f.write(chunk)
    except Exception as e:
        logger.error(f"Failed to save file: {e!s}")
        return JSONResponse(
            {"error": "Failed to save file"},
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    return {
        "project_id": project_id,
        "filename": file.filename,
        "file_id": file_id,
        "content_type": file.content_type,
        "app_name": app_settings.APP_NAME,
        "app_version": app_settings.APP_VERSION,
        "signal": "File uploaded successfully",
    }
