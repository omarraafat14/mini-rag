from datetime import UTC, datetime

from bson.objectid import ObjectId
from pydantic import BaseModel, ConfigDict, Field


class Asset(BaseModel):
    id: ObjectId | None = Field(default=None, alias="_id", description="MongoDB ObjectId")
    asset_project_id: ObjectId = Field(
        ..., description="The unique identifier of the project"
    )
    asset_type: str = Field(..., min_length=1)
    asset_name: str = Field(..., min_length=1)
    asset_size: int | None = Field(default=None, gt=0)
    asset_config: dict | None = Field(default=None)
    asset_pushed_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )

    @classmethod
    def get_indexes(cls):
        return [
            {
                "fields": [("asset_project_id", 1)],
                "unique": False,
                "name": "asset_project_id_index",
            },
            {
                "fields": [("asset_project_id", 1), ("asset_name", 1)],
                "unique": True,
                "name": "asset_project_id_name_index",
            },
        ]
