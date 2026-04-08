# 04 - API Design

## Purpose
Define the API endpoints, request/response contracts, validation strategy, and data interaction for the backend system.

## Scope
This document specifies how the API exposes functionality for book management, chatbot interaction, and semantic search.

---

## Base URL

`/api`

---

## Endpoints Overview

### Health Check
- `GET /health`
- Purpose: Verify if the service is running

---

### Book API

#### Create Book
- `POST /api/books/`

**Request Body**
```json
{
	"title": "string",
	"author": "string",
	"publication_date": "YYYY-MM-DD",
	"summary": "string"
}
```

**Response**
```json
{
	"id": 1,
	"title": "string",
	"author": "string",
	"publication_date": "YYYY-MM-DD",
	"summary": "string"
}
```

#### List / Search Books
- `GET /api/books/`

**Query Parameters**
- `title` (optional, partial match)
- `author` (optional, partial match)

**Example**
```text
/api/books/?author=tolkien
```

**Response**
```json
[
	{
		"id": 1,
		"title": "The Hobbit",
		"author": "J.R.R. Tolkien",
		"publication_date": "1937-09-21",
		"summary": "..."
	}
]
```

### Chatbot API

#### Ask Question
- `POST /api/chatbot/ask`

**Request Body**
```json
{
	"question": "How to create a list in Python?"
}
```

**Response**
```json
{
	"answer": "In Python, you can create a list using square brackets..."
}
```

Notes:
- Request contract is always `{"question": "string"}`
- Response contract is always `{"answer": "string"}`
- Out-of-scope or blocked questions still return `200` with the same `answer` field

### Semantic Search API

#### Search Documents
- `POST /api/search/`

**Request Body**
```json
{
	"query": "machine learning basics",
	"top_k": 3
}
```

`top_k` is optional and defaults to `3`.

**Response**
```json
{
	"results": [
		{
			"document": "sample_doc_1.txt",
			"content": "...",
			"score": 0.87
		}
	],
	"mode": "semantic"
}
```

## Validation Strategy

- Use Pydantic schemas for all inputs and outputs
- Enforce:
	- required fields
	- correct data types
	- string length limits where applicable
- Normalize validation errors as `{"error": "..."}` with status `400`

## Error Handling Strategy

Standard error format:

```json
{
	"error": "description of the problem"
}
```

- `400` -> validation errors
- `404` -> resource not found (if used by future endpoints)
- `500` -> unexpected errors

## SQLite Usage Plan

- SQLAlchemy ORM used for database interaction
- Single table: `books`
- Fields:
	- `id` (primary key)
	- `title`
	- `author`
	- `publication_date`
	- `summary`

## Testing Strategy (API Level)

Validate:
- status codes
- response schemas
- filtering behavior

Include:
- positive cases
- invalid payloads
- empty search results

## Notes

The API design prioritizes simplicity, clarity, and consistency to ensure ease of testing and evaluation.
