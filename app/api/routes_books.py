from fastapi import APIRouter, HTTPException

from app.schemas.book_schema import BookCreate, BookRead
from app.services.book_service import BookService

router = APIRouter(prefix="/books", tags=["books"])
service = BookService()


@router.get("/", response_model=list[BookRead])
def list_books(title: str | None = None, author: str | None = None) -> list[BookRead]:
    # Keep the transport layer thin: routing, validation, and serialization stay here,
    # while filtering semantics remain centralized in the service for easier evolution.
    return service.list_books(title=title, author=author)


@router.post("/", response_model=BookRead, status_code=201)
def create_book(payload: BookCreate) -> BookRead:
    # The route delegates persistence rules to the service to avoid duplicating domain
    # behavior across endpoints and keep API handlers predictable during review.
    return service.create_book(payload)


@router.delete("/{book_id}")
def delete_book(book_id: int) -> dict[str, str]:
    deleted = service.delete_book(book_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Book not found")

    return {"status": "deleted"}
