from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="User search query")
    method: Literal["vsm", "boolean"] = Field(
        default="vsm", description="Retrieval algorithm: 'vsm' or 'boolean'"
    )
    top_k: Literal[5, 10] = Field(default=5, description="Number of top results")


class ReindexRequest(BaseModel):
    n_docs: int = Field(default=300, ge=100, le=1000)
    csv_path: Optional[str] = None


class QueryAnalysis(BaseModel):
    raw_query: str
    normalized_query: str
    tokens: List[str]
    clean_text: str


class GameResult(BaseModel):
    rank: int
    doc_id: str
    title: str
    genres: str
    tags: str
    description: str
    matched_terms: List[str]
    score: float


class SearchResponse(BaseModel):
    method: Literal["vsm", "boolean"]
    score_label: str
    top_k: int
    total_found: int
    elapsed_ms: float
    query_analysis: QueryAnalysis
    results: List[GameResult]


class IndexStatsResponse(BaseModel):
    status: str
    csv_path: str
    indexed_docs: int
    total_valid_docs: int
    vocabulary_size: int
    seed: int
