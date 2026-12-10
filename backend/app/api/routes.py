import time
from fastapi import APIRouter, HTTPException

from app.schemas import (
    IndexStatsResponse,
    QueryAnalysis,
    ReindexRequest,
    SearchRequest,
    SearchResponse,
)
from app.services.indexer import index_store
from app.services.preprocessor import preprocess_text
from app.services.retriever import retrieve_boolean, retrieve_vsm

router = APIRouter(prefix="/api", tags=["IR Engine"])


@router.get("/health")
def health_check():
    return {"status": "ok", "indexed_docs": index_store.n_docs}


@router.get("/stats", response_model=IndexStatsResponse)
def get_stats():
    return IndexStatsResponse(
        status="ready" if not index_store.df.empty else "uninitialized",
        csv_path=index_store.csv_path,
        indexed_docs=index_store.n_docs,
        total_valid_docs=index_store.total_valid_docs,
        vocabulary_size=len(index_store.inverted_index),
        seed=index_store.seed,
    )


@router.post("/reindex", response_model=IndexStatsResponse)
def reindex_dataset(payload: ReindexRequest):
    target_csv = payload.csv_path or index_store.csv_path
    try:
        index_store.build(csv_path=target_csv, n_docs=payload.n_docs)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Indexing failed: {exc}") from exc

    return get_stats()


@router.post("/search", response_model=SearchResponse)
def search_games(payload: SearchRequest):
    query = payload.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Search query cannot be empty.")

    t0 = time.perf_counter()
    prep = preprocess_text(query)

    if payload.method == "vsm":
        results = retrieve_vsm(query, index_store, top_k=payload.top_k)
        score_label = "Cosine Similarity"
    else:
        results = retrieve_boolean(query, index_store, top_k=payload.top_k)
        score_label = "Matched Term Score"

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    return SearchResponse(
        method=payload.method,
        score_label=score_label,
        top_k=payload.top_k,
        total_found=len(results),
        elapsed_ms=elapsed_ms,
        query_analysis=QueryAnalysis(
            raw_query=query,
            normalized_query=str(prep["normalized"]),
            tokens=list(prep["tokens"]),
            clean_text=str(prep["clean_text"]),
        ),
        results=results,
    )
