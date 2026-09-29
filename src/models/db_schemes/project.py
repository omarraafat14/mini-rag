from bson.objectid import ObjectId
from pydantic import BaseModel, ConfigDict, Field, field_validator


class Project(BaseModel):
    id: ObjectId | None = Field(
        default=None, alias="_id", description="MongoDB ObjectId"
    )
    project_id: str = Field(..., description="The unique identifier of the project")

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )

    @field_validator("project_id")
    def validate_project_id(cls, value: str) -> str:
        if not value.isalnum():
            raise ValueError("Project ID can only contain alphanumeric characters")
        return value


    @classmethod
    def get_indexes(cls):
        return [
            {
                "fields": [("project_id", 1)],
                "unique": True,
                "name": "unique_project_id_index",
            }
        ]