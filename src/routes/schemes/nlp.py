from pydantic import BaseModel, Field


class PushRequest(BaseModel):
    do_reset: bool | None = Field(
        False, description="Whether to reset the processing state before starting"
    )


class SearchRequest(BaseModel):
    query: str = Field(..., description="The search query")
    top_k: int | None = Field(
        5, description="The number of top results to return (default: 5)"
    )
