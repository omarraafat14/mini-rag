from dotenv import load_dotenv
from fastapi import FastAPI

from routes.base import base_router

load_dotenv(".env")
app = FastAPI()
app.include_router(base_router)
