from contextlib import asynccontextmanager

from fastapi import FastAPI
from pymongo import AsyncMongoClient

from helpers.config import get_settings
from routes import base_router, data_router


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
    try:
        yield
    finally:
        # Teardown: Cleanly close connection pool on shutdown
        await client.close()


app = FastAPI(lifespan=lifespan)

app.include_router(base_router)
app.include_router(data_router)
