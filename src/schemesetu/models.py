from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class Passage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    scheme_id: str
    scheme_name: str
    section: str
    text: str
    source_url: HttpUrl
    publisher: str
    language: str
    accessed_at: str
    source_note: str


class SearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(min_length=2, max_length=2000)
    top_k: int | None = Field(default=None, ge=1, le=10)


class SearchResult(BaseModel):
    scheme_id: str
    scheme_name: str
    section: str
    passage: str
    source_url: HttpUrl
    publisher: str
    language: str
    accessed_at: str
    similarity: float


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]
    no_reliable_match: bool
    threshold: float
