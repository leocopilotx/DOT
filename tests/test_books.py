import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.core.database import SessionLocal
from app.main import app
from app.models.book import Book

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_book_service_state() -> None:
    with SessionLocal() as db:
        db.execute(delete(Book))
        db.commit()


def test_create_book_success() -> None:
    payload = {
        "title": "Clean Architecture",
        "author": "Robert C. Martin",
        "publication_date": "2017-09-20",
        "summary": "Software architecture principles",
    }

    response = client.post("/api/books/", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["title"] == payload["title"]
    assert body["author"] == payload["author"]
    assert body["publication_date"] == payload["publication_date"]
    assert body["summary"] == payload["summary"]


def test_filter_books_by_author() -> None:
    client.post(
        "/api/books/",
        json={
            "title": "The Hobbit",
            "author": "J.R.R. Tolkien",
            "publication_date": "1937-09-21",
            "summary": "A fantasy adventure.",
        },
    )

    response = client.get("/api/books/?author=tolkien")

    assert response.status_code == 200
    items = response.json()
    assert isinstance(items, list)
    assert len(items) == 1
    assert any("tolkien" in item["author"].lower() for item in items)


def test_invalid_payload_returns_400() -> None:
    response = client.post(
        "/api/books/",
        json={
            "title": "Broken Payload",
            "author": "Unknown",
        },
    )

    assert response.status_code == 400
    assert response.json().get("error")


def test_delete_book_success() -> None:
    create_response = client.post(
        "/api/books/",
        json={
            "title": "Delete Me",
            "author": "Test Author",
            "publication_date": "2024-01-01",
            "summary": "This record will be deleted.",
        },
    )
    created = create_response.json()

    delete_response = client.delete(f"/api/books/{created['id']}")

    assert delete_response.status_code == 200
    assert delete_response.json() == {"status": "deleted"}

    list_response = client.get("/api/books/")
    assert list_response.status_code == 200
    assert list_response.json() == []
