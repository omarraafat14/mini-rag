import os

from fastapi import APIRouter

base_router = APIRouter(
    prefix="/api/v1",
    tags=["api_v1"],
)


@base_router.get("/")
async def read_root():
    app_name = os.getenv("APP_NAME", "Mini RAG")
    app_version = os.getenv("APP_VERSION", "1.0.0")
    return {
        "app_name": app_name,
        "app_version": app_version,
    }
