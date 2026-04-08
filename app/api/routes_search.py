from fastapi import APIRouter

from app.schemas.search_schema import SearchRequest, SearchResponse
from app.services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["semantic-search"])
service = SearchService()


@router.post("/", response_model=SearchResponse)
def semantic_search(payload: SearchRequest) -> SearchResponse:
    # The route remains intentionally thin so retrieval strategy (semantic-first,
    # constrained fallback behavior, and contract handling) is enforced in one service layer.
    return service.search(payload)
