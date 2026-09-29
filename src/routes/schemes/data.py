from pydantic import BaseModel, Field


class ProcessRequest(BaseModel):
    file_id: str | None = Field(None, description="The ID of the file to process")
    chunk_size: int | None = Field(
        100, description="The size of each chunk to process (in bytes)"
    )
    overlap_size: int | None = Field(
        20, description="The size of the overlap between chunks (in bytes)"
    )
    do_reset: bool | None = Field(
        False, description="Whether to reset the processing state before starting"
    )

    # project_id: str = Field(..., description="The ID of the project")
