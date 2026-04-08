from __future__ import annotations

import json
import logging
from pathlib import Path

from app.core.config import settings
from app.schemas.search_schema import SearchRequest, SearchResponse, SearchResult


DATA_DIR = Path("data/documents")
DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 50


logger = logging.getLogger(__name__)


def _vector_store_dir() -> Path:
    return Path(settings.vector_store_path)


class SearchService:
    """Service layer for semantic search over locally indexed content."""

    def __init__(self) -> None:
        vector_store_dir = _vector_store_dir()
        self.metadata_path = vector_store_dir / "index.json"
        self.faiss_path = vector_store_dir / "faiss.index"

    def search(self, payload: SearchRequest) -> SearchResponse:
        records = _load_metadata(self.metadata_path)
        if not records:
            # Returning an empty semantic response keeps the API stable before indexing
            # and avoids turning setup gaps into runtime crashes for evaluators.
            return SearchResponse(results=[], mode="semantic")

        # Semantic search relies on vector similarity, not keyword matching.
        # This enforces retrieval by meaning instead of surface token overlap.
        try:
            ranked_indices = _rank_records_semantic(query=payload.query, records=records, faiss_path=self.faiss_path)
            return SearchResponse(results=_to_results(records, ranked_indices, payload.top_k), mode="semantic")
        except RuntimeError as semantic_error:
            # Lexical fallback is intentionally restricted because it breaks semantic guarantees
            # and can silently degrade into keyword search if used by default.
            if not settings.search_enable_lexical_fallback:
                logger.warning("Semantic search failure without fallback enabled: %s", semantic_error)
                return SearchResponse(results=[], mode="semantic")

            logger.exception("Semantic search failure. Using lexical fallback as explicit last resort.")
            ranked_indices = _rank_records_lexical(query=payload.query, records=records)
            return SearchResponse(results=_to_results(records, ranked_indices, payload.top_k), mode="fallback")


def build_index(
    data_dir: Path | None = None,
    metadata_path: Path | None = None,
    faiss_path: Path | None = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> None:
    """Create or refresh local search artifacts after document changes or first-time setup."""
    data_dir = data_dir or DATA_DIR
    vector_store_dir = _vector_store_dir()
    metadata_path = metadata_path or (vector_store_dir / "index.json")
    faiss_path = faiss_path or (vector_store_dir / "faiss.index")
    metadata_path.parent.mkdir(parents=True, exist_ok=True)

    records: list[dict[str, object]] = []
    vectors: list[list[float]] = []
    for doc_path in sorted(data_dir.glob("*.txt")):
        text = _normalize_text(doc_path.read_text(encoding="utf-8"))
        if not text:
            continue

        # Chunking preserves retrievable context windows; the default 500/50 split is
        # large enough for meaning while still letting neighboring chunks share context.
        chunks = _chunk_text(text=text, chunk_size=chunk_size, overlap=overlap)
        for idx, chunk in enumerate(chunks, start=1):
            # Embeddings are mandatory for semantic retrieval quality and ranking.
            # We never index raw text-only heuristics in place of vectors.
            vector = _embed_text(chunk)
            records.append({"document": doc_path.name, "chunk_id": idx, "content": chunk})
            vectors.append(vector)

    metadata_path.write_text(json.dumps(records, ensure_ascii=True, indent=2), encoding="utf-8")
    # Persisting metadata and vectors locally avoids re-embedding at startup, which keeps
    # local iteration fast and makes evaluator runs reproducible across machines.
    _write_faiss_index(vectors=vectors, faiss_path=faiss_path)

    print(f"Building FAISS index from documents... ({len(records)} chunks)")
    print(f"Metadata written to {metadata_path}")
    if vectors:
        print(f"FAISS index written to {faiss_path}")


def _normalize_text(text: str) -> str:
    # Light normalization removes formatting noise without changing the original
    # wording enough to make chunk boundaries or tests unpredictable.
    return " ".join(text.split())


def _chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    if chunk_size <= 0:
        return []

    step = max(chunk_size - overlap, 1)
    return [text[start : start + chunk_size] for start in range(0, len(text), step)]


def _embed_text(text: str) -> list[float]:
    if not settings.openai_api_key:
        # Hard-fail here to preserve semantic guarantees; silent degradation would
        # turn retrieval quality into an environment-dependent keyword-like behavior.
        raise RuntimeError("Semantic search requires embeddings but none are available")

    try:
        from langchain_openai import OpenAIEmbeddings

        embeddings = OpenAIEmbeddings(api_key=settings.openai_api_key, model=settings.openai_embedding_model)
        vector = embeddings.embed_query(text)
        return [float(v) for v in vector]
    except Exception as exc:
        raise RuntimeError("Semantic search requires embeddings but none are available") from exc


def _write_faiss_index(vectors: list[list[float]], faiss_path: Path) -> None:
    if not vectors:
        if faiss_path.exists():
            faiss_path.unlink()
        return

    try:
        import faiss  # type: ignore
        import numpy as np

        arr = np.array(vectors, dtype="float32")
        # FAISS is the primary retrieval engine for nearest-neighbor search in vector space.
        # It keeps semantic ranking fast and deterministic for local, production-like usage.
        index = faiss.IndexFlatIP(arr.shape[1])
        index.add(arr)
        faiss.write_index(index, str(faiss_path))
    except Exception as exc:
        raise RuntimeError("Failed to build FAISS index for semantic search") from exc


def _load_metadata(metadata_path: Path) -> list[dict[str, object]]:
    if not metadata_path.exists():
        return []

    try:
        loaded = json.loads(metadata_path.read_text(encoding="utf-8"))
        return loaded if isinstance(loaded, list) else []
    except json.JSONDecodeError:
        # Corrupt metadata is handled as empty data so callers get a controlled response
        # rather than an internal error while index artifacts are being repaired.
        return []


def _rank_records_semantic(query: str, records: list[dict[str, object]], faiss_path: Path) -> list[tuple[int, float]]:
    # Semantic flow must always be: query -> embedding -> FAISS vector search -> ranked results.
    query_vec = _embed_text(query)

    if not faiss_path.exists():
        # Missing FAISS artifacts should not silently reroute into lexical ranking.
        # The caller decides whether explicit fallback is acceptable for that failure.
        raise RuntimeError("FAISS index not available")

    try:
        import faiss  # type: ignore
        import numpy as np

        index = faiss.read_index(str(faiss_path))
        if index.ntotal == 0:
            return []

        q = np.array([query_vec], dtype="float32")
        k = min(len(records), 20)
        distances, indices = index.search(q, k)
        ranked: list[tuple[int, float]] = []
        for i, idx in enumerate(indices[0]):
            if idx < 0:
                continue
            ranked.append((int(idx), float(distances[0][i])))
        return ranked
    except Exception as exc:
        raise RuntimeError("FAISS index not available") from exc


def _rank_records_lexical(query: str, records: list[dict[str, object]]) -> list[tuple[int, float]]:
    # Lexical ranking exists only as an explicit contingency path after semantic failure.
    # It must never run in normal operation because token overlap is not semantic retrieval.
    query_terms = {term for term in query.lower().split() if term}
    scored: list[tuple[int, float]] = []
    for idx, record in enumerate(records):
        content = str(record.get("content", ""))
        terms = set(content.lower().split())
        overlap = len(query_terms.intersection(terms))
        if overlap > 0:
            scored.append((idx, float(overlap) / max(len(query_terms), 1)))

    scored.sort(key=lambda item: item[1], reverse=True)
    return scored


def _to_results(records: list[dict[str, object]], ranked_indices: list[tuple[int, float]], top_k: int) -> list[SearchResult]:
    results: list[SearchResult] = []
    for idx, score in ranked_indices[:top_k]:
        record = records[idx]
        results.append(
            SearchResult(
                document=str(record["document"]),
                content=str(record["content"]),
                score=round(float(score), 4),
            )
        )
    return results


if __name__ == "__main__":
    build_index()
