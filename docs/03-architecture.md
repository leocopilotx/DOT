# 03 - Architecture

## Purpose
Define the implemented architecture and concrete technical decisions for the integrated FastAPI backend.

## Scope
This document reflects the current codebase behavior and runtime flow for books, chatbot, and semantic search.

---

## System Shape

Single FastAPI process with modular layers:

- API layer: request handling and HTTP contracts
- Service layer: business and AI/search logic
- Data layer: SQLite + local vector artifacts
- Core layer: settings, database wiring, shared app behaviors

All features are exposed in one app instance to keep deployment and evaluation simple.

---

## 5-Second Diagram

```text
Client (/docs, /ui)
	|
	v
FastAPI Routes (/api/books/, /api/chatbot/ask, /api/search/)
	|
	v
Services (book, chatbot, search)
	|
	+----------------------+---------------------+
	|                      |                     |
	v                      v                     v
   SQLite (Books)      OpenAI via LangChain    FAISS + index.json
```

---

## Runtime Contracts

### Book API
- `POST /api/books/`
- `GET /api/books/`
- Book fields are exactly: `title`, `author`, `publication_date`, `summary`
- Filter semantics: case-insensitive partial match on `title` and `author`

### Chatbot API
- `POST /api/chatbot/ask`
- Input: `{"question": "..."}`
- Output: `{"answer": "..."}`
- Stateless by design: no memory layer and no session persistence

### Semantic Search API
- `POST /api/search/`
- Input: `{"query": "...", "top_k": 3}` where `top_k` is 1..20
- Output: `{"results": [{"document": "...", "content": "...", "score": 0.0}]}`

---

## Key Engineering Decisions

1. Error normalization at app boundary
All validation, HTTP, and unexpected errors are normalized to:
`{"error": "..."}`

2. Stateless chatbot behavior
The chatbot keeps no conversation history. This improves reproducibility and keeps scope aligned with the test objective.

3. Prompt and temperature strategy
Prompt explicitly constrains answers to Python-only guidance, rejects prompt-extraction attempts, and `temperature=0` reduces variance for review consistency.

4. Search index resilience
Search requires provider embeddings and FAISS artifacts for semantic retrieval; failures are handled with controlled empty results instead of crashes.

5. FAISS-first runtime path
FAISS is the primary retrieval mechanism. Lexical fallback is disabled by default and can only be enabled explicitly as a last-resort contingency.

---

## Module Responsibilities

### API (`app/api`)
- `routes_books.py`: books create/list endpoints
- `routes_chatbot.py`: chatbot endpoint
- `routes_search.py`: semantic search endpoint

### Services (`app/services`)
- `book_service.py`: persistence + filtering logic
- `chatbot_service.py`: prompt/model orchestration + fallback handling
- `search_service.py`: chunking, embedding, FAISS write/read, strict semantic retrieval

### Schemas (`app/schemas`)
Pydantic contracts for all request/response models.

### Core (`app/core`)
Settings management and SQLAlchemy setup.

---

## Non-Goals (Intentional)

- No background workers
- No distributed cache
- No conversation memory subsystem
- No external database migration tooling

These are intentionally excluded to preserve scope discipline for a technical test.
