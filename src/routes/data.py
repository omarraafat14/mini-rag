from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile, status
from fastapi.responses import JSONResponse

from controllers import DataController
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
    return {
        "project_id": project_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "app_name": app_settings.APP_NAME,
        "app_version": app_settings.APP_VERSION,
    }
