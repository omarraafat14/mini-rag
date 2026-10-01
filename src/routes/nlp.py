import logging

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from controllers import NLPController
from models.ChunkModel import ChunkModel
from models.ProjectModel import ProjectModel

from .schemes.nlp import PushRequest, SearchRequest

nlp_router = APIRouter(
    prefix="/api/v1/nlp",
    tags=["api_v1", "nlp"],
)
logger = logging.getLogger(__name__)


@nlp_router.post("/index/push/{project_id}")
async def index(
    request: Request,
    project_id: str,
    push_request: PushRequest,
):
    chunk_model = await ChunkModel.create_instance(request.app.state.db)
    project_model = await ProjectModel.create_instance(request.app.state.db)
    project = await project_model.get_or_create_project(project_id)

    if not project:
        return JSONResponse(
            status_code=404, content={"message": f"Project {project_id} not found."}
        )

    nlp_controller = NLPController(
        generation_client=request.app.state.generation_client,
        embedding_client=request.app.state.embedding_client,
        vector_db_client=request.app.state.vector_db_client,
    )

    has_records = True
    page_no = 1
    idx = 0

    while has_records:
        page_chunks = await chunk_model.get_chunks_by_project_id(
            project_id=project.id, page_no=page_no
        )
        if len(page_chunks):
            page_no += 1

        if not page_chunks or len(page_chunks) == 0:
            has_records = False
            break

        chunks_ids = list(range(idx, idx + len(page_chunks)))
        idx += len(page_chunks)

        is_inserted = nlp_controller.add_documents_to_collection(
            project_id=project_id,
            chunks=page_chunks,
            records_ids=chunks_ids,
            do_reset=push_request.do_reset,
        )
        if not is_inserted:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "message": f"Failed to insert documents for project {project_id}."
                },
            )

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"message": f"Successfully pushed documents for project {project_id}."},
    )


@nlp_router.get("/index/info/{project_id}")
async def get_project_index_info(request: Request, project_id: str):
    project_model = await ProjectModel.create_instance(request.app.state.db)
    project = await project_model.get_or_create_project(project_id)

    if not project:
        return JSONResponse(
            status_code=404, content={"message": f"Project {project_id} not found."}
        )

    nlp_controller = NLPController(
        generation_client=request.app.state.generation_client,
        embedding_client=request.app.state.embedding_client,
        vector_db_client=request.app.state.vector_db_client,
    )

    collection_info = nlp_controller.get_collection_info(project_id=project_id)

    if not collection_info:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"message": f"No index information found for project {project_id}."},
        )

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"collection_info": collection_info},
    )


@nlp_router.post("/index/search/{project_id}")
async def search_project_index(
    request: Request, project_id: str, search_request: SearchRequest
):
    project_model = await ProjectModel.create_instance(request.app.state.db)
    project = await project_model.get_or_create_project(project_id)

    if not project:
        return JSONResponse(
            status_code=404, content={"message": f"Project {project_id} not found."}
        )

    nlp_controller = NLPController(
        generation_client=request.app.state.generation_client,
        embedding_client=request.app.state.embedding_client,
        vector_db_client=request.app.state.vector_db_client,
    )

    # Search in the vector database
    search_results = nlp_controller.search_vector_db_collection(
        project_id=project_id,
        query=search_request.query,
        top_k=search_request.top_k,
    )

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"search_results": search_results},
    )
