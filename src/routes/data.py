import logging
import os
from typing import Annotated

import aiofiles
from fastapi import APIRouter, Depends, File, Request, UploadFile, status
from fastapi.responses import JSONResponse

from controllers import DataController, ProcessController
from helpers.config import Settings, get_settings
from models import ResponseStatus
from models.AssetModel import AssetModel
from models.ChunkModel import ChunkModel
from models.db_schemes import Asset, DataChunk
from models.ProjectModel import ProjectModel

from .schemes import ProcessRequest

data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
)
logger = logging.getLogger(__name__)


@data_router.post("/upload/{project_id}")
async def upload_data(
    request: Request,
    project_id: str,
    file: Annotated[UploadFile, File()],
    app_settings: Annotated[Settings, Depends(get_settings)],
):
    project_model = await ProjectModel.create_instance(request.app.state.db)
    project = await project_model.get_or_create_project(project_id)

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
    # store assets to database
    asset_model = await AssetModel.create_instance(request.app.state.db)
    asset_resource = Asset(
        asset_project_id=project.id,
        asset_type="file",
        asset_name=file_id,
        asset_size=os.path.getsize(file_path),
    )
    asset_instance = await asset_model.create_asset(asset_resource)
    return {
        # "project_id": str(project.id),
        "file_id": str(asset_instance.id),
        "signal": ResponseStatus.FILE_UPLOAD_SUCCESS.value,
    }


@data_router.post("/process/{project_id}")
async def process(
    request: Request,
    project_id: str,
    process_request: ProcessRequest,
    app_settings: Annotated[Settings, Depends(get_settings)],
):
    project_model = await ProjectModel.create_instance(request.app.state.db)
    project = await project_model.get_or_create_project(project_id)

    chunk_model = await ChunkModel.create_instance(request.app.state.db)
    asset_model = await AssetModel.create_instance(request.app.state.db)

    # file_id = process_request.file_id
    chunk_size = process_request.chunk_size or app_settings.FILE_DEFAULT_CHUNK_SIZE
    overlap_size = process_request.overlap_size or app_settings.FILE_DEFAULT_OVERLAP_SIZE
    do_reset = process_request.do_reset or False

    project_files_ids = {}
    if process_request.file_id:
        asset = await asset_model.get_asset(
            asset_project_id=project.id,
            asset_name=process_request.file_id,
        )
        if not asset:
            return JSONResponse(
                {"error": ResponseStatus.NO_FILES_ERROR.value},
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        project_files_ids = {asset.id: asset.asset_name}
    else:
        project_files = await asset_model.get_all_project_Assets(project.id, "file")
        project_files_ids = {
            project_file.id: project_file.asset_name for project_file in project_files
        }

    if len(project_files_ids) == 0:
        return JSONResponse(
            {"error": ResponseStatus.NO_FILES_ERROR.value},
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    process_controller = ProcessController(project_id)

    if do_reset:
        deleted_count = await chunk_model.delete_chunks_by_project_id(project.id)
        logger.info(f"Deleted {deleted_count} chunks for project {project_id}")

    no_records = 0
    no_files = 0
    for asset_id, file_id in project_files_ids.items():
        file_chunks = process_controller.process_file_content(
            file_id, chunk_size=chunk_size, overlap_size=overlap_size
        )
        if not file_chunks:
            return JSONResponse(
                {"error": ResponseStatus.FILE_UPLOAD_FAILED.value},
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        file_chunks_records = [
            DataChunk(
                chunk_text=chunk.page_content,
                chunk_metadata=chunk.metadata,
                chunk_order=i + 1,
                chunk_project_id=project.id,
                chunk_asset_id=asset_id,
            )
            for i, chunk in enumerate(file_chunks)
        ]

        no_records += await chunk_model.create_bulk_chunks(
            file_chunks_records, batch_size=100
        )
        no_files += 1

    return JSONResponse(
        {
            "message": ResponseStatus.FILE_UPLOAD_SUCCESS.value,
            "inserted_chunks": no_records,
            "processed_files": no_files,
        },
        status_code=status.HTTP_200_OK,
    )
