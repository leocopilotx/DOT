from pydantic import BaseModel, Field
from typing import Literal


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    top_k: int = Field(default=3, ge=1, le=20)


class SearchResult(BaseModel):
    document: str
    content: str
    score: float


class SearchResponse(BaseModel):
    results: list[SearchResult]
    mode: Literal["semantic", "fallback"]
