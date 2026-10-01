from contextlib import asynccontextmanager

from fastapi import FastAPI
from pymongo import AsyncMongoClient

from helpers.config import get_settings
from routes import base_router, data_router
from stores.llm.LLMProviderFactory import LLMProviderFactory


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize settings and MongoDB client
    settings = get_settings()
    client = AsyncMongoClient(settings.MONGODB_URL)
    # Ping server to verify active connection
    await client.admin.command("ping")
    # Store client & db on app.state for route access
    app.state.mongo_client = client
    app.state.db = client[settings.MONGODB_DATABASE]

    llm_provider_factory = LLMProviderFactory(settings)
    app.state.generation_client = llm_provider_factory.create(settings.GENERATION_BACKEND)
    app.state.generation_client.set_generation_model(settings.GENERATION_MODEL_ID)

    app.state.embedding_client = llm_provider_factory.create(settings.EMBEDDING_BACKEND)
    app.state.embedding_client.set_embedding_model(
        settings.EMBEDDING_MODEL_ID, settings.EMBEDDING_MODEL_SIZE
    )

    try:
        yield
    finally:
        # Teardown: Cleanly close connection pool on shutdown
        await client.close()


app = FastAPI(lifespan=lifespan)

app.include_router(base_router)
app.include_router(data_router)
