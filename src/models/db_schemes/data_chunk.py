from typing import Any

from bson.objectid import ObjectId
from pydantic import BaseModel, ConfigDict, Field


class DataChunk(BaseModel):
    id: ObjectId | None = Field(default=None, alias="_id", description="MongoDB ObjectId")
    chunk_text: str = Field(
        ..., min_length=1, description="The text content of the data chunk"
    )
    chunk_metadata: dict[str, Any] = Field(
        ..., description="The metadata for the data chunk"
    )
    chunk_order: int = Field(
        ...,
        gt=0,
        description="The order of the data chunk within the project",
    )
    chunk_project_id: ObjectId = Field(
        ..., description="The unique identifier of the project this data chunk belongs to"
    )
    chunk_asset_id: ObjectId = Field(
        ..., description="The unique identifier of the asset this data chunk belongs to"
    )

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )

    @classmethod
    def get_indexes(cls):
        return [
            {
                "fields": [("chunk_project_id", 1)],
                "unique": False,
                "name": "chunk_project_index",
            },
            # {
            #     "fields": [("chunk_project_id", 1), ("chunk_order", 1)],
            #     "unique": True,
            #     "name": "unique_chunk_order_per_project_index",
            # },
        ]


class RetrievedDocument(BaseModel):
    text: str
    score: float

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )
