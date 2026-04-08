# Integrated AI Backend Technical Test

Single FastAPI project that combines:
- Book API with SQLite persistence
- AI chatbot with LangChain + OpenAI
- Semantic search with embeddings + FAISS

The implementation is intentionally simple, deterministic, and evaluator-first.

This project can be fully evaluated either via API (Swagger) or via the built-in Web UI at `/ui`.

## Web UI (Recommended for Evaluation)

This project includes a minimal built-in web interface that supports full system testing without relying on Swagger or curl.

Access it at:
- `http://localhost:8000/ui`
- `http://127.0.0.1:8000/ui`

This is the fastest way to evaluate the system end-to-end.

Through the Web UI, you can:
- Create and search books
- Interact with the Python-only chatbot
- Run semantic search queries
- Use system controls (index rebuild guidance and health/status checks)

## Quick Start

1. Create and activate virtual environment
   - Windows PowerShell
     - `python -m venv .venv`
     - `.venv\Scripts\Activate.ps1`
   - Linux/macOS
     - `python3 -m venv .venv`
     - `source .venv/bin/activate`
2. Install dependencies
   - `pip install -r requirements.txt`
3. Configure environment
   - Windows: `copy .env.example .env`
   - Linux/macOS: `cp .env.example .env`
   - Set `OPENAI_API_KEY` in `.env` (required for chatbot provider calls and semantic embeddings)
4. Run API
   - `uvicorn app.main:app --reload`
5. Open reviewer surfaces
   - Swagger UI: http://127.0.0.1:8000/docs
   - Chatbot UI: http://127.0.0.1:8000/ui

## How To Evaluate (Exact Steps)

1. Health check
   - Request: `GET /health`
   - Expected: `200` with `{"status":"ok"}`
2. Create a book
   - Request: `POST /api/books/`
   - Body:
     ```json
     {
       "title": "Clean Architecture",
       "author": "Robert C. Martin",
       "publication_date": "2017-09-20",
       "summary": "Software architecture principles"
     }
     ```
   - Expected: `201` with `id`, `title`, `author`, `publication_date`, `summary`
3. Validate filter behavior
   - Request: `GET /api/books/?author=martin`
   - Expected: `200` with case-insensitive, partial-match results
4. Validate chatbot contract
   - Request: `POST /api/chatbot/ask`
   - Body: `{"question": "How to create a list in Python?"}`
   - Expected: `200` with `{"answer":"..."}`
5. Validate semantic search contract
   - Request: `POST /api/search/`
   - Body: `{"query":"machine learning basics","top_k":3}`
   - Expected: `200` with `{"results":[{"document":"...","content":"...","score":0.0}],"mode":"semantic"}`
6. Run deterministic tests
   - Command: `python -m pytest -q`

## 5-Second Architecture

```text
Client (/docs, /ui)
       |
       v
FastAPI Routes (/api/books/, /api/chatbot/ask, /api/search/)
       |
       v
Services (book_service, chatbot_service, search_service)
       |
       +----------------------+---------------------+
       |                      |                     |
       v                      v                     v
   SQLite (Books)      OpenAI via LangChain    FAISS + index.json
```

## API Contracts

Book create/read fields are exactly:
- `title`
- `author`
- `publication_date`
- `summary`

Validation and runtime errors are normalized as:
```json
{"error": "..."}
```

## Chatbot Design Choices

- Stateless by design: each request is independent and reproducible
- Prompt is explicit and Python-focused
- Model config uses `temperature=0` for consistency
- Missing API key fallback:
  - `OpenAI API key is not configured. Set OPENAI_API_KEY in .env to enable AI responses.`
- Runtime failure fallback:
  - `I could not process your request right now. Please try again.`

## Semantic Search Design Choices

- Deterministic chunking strategy: 500-character chunks with 50-character overlap
- Query/document embeddings are required for semantic retrieval
- FAISS index persisted to `vector_store/faiss.index`
- Metadata persisted to `vector_store/index.json`
- Semantic pipeline is strict: query -> embedding -> FAISS -> ranked results
- Empty/missing artifacts return `{"results": [], "mode": "semantic"}` instead of crashing
- Lexical fallback is disabled by default and only allowed as explicit last resort via configuration

Rebuild index:
- `python scripts/build_index.py`
- `python -m app.services.search_service`

## cURL Examples

```bash
curl -X POST "http://127.0.0.1:8000/api/books/" \
  -H "Content-Type: application/json" \
  -d '{"title":"The Hobbit","author":"J.R.R. Tolkien","publication_date":"1937-09-21","summary":"A fantasy adventure"}'
```

```bash
curl -X POST "http://127.0.0.1:8000/api/chatbot/ask" \
  -H "Content-Type: application/json" \
  -d '{"question":"Explain Python lists with a small example."}'
```

```bash
curl -X POST "http://127.0.0.1:8000/api/search/" \
  -H "Content-Type: application/json" \
  -d '{"query":"semantic retrieval","top_k":3}'
```

## Reviewer Checklist

- [ ] App starts with `uvicorn app.main:app --reload`
- [ ] Swagger is reachable at `/docs`
- [ ] Chatbot UI is reachable at `/ui`
- [ ] Book API create/filter contracts are correct
- [ ] Chatbot always returns `{"answer": "..."}`
- [ ] Search always returns `results` list with `document`, `content`, `score`, and `mode`
- [ ] Errors are normalized as `{"error": "..."}`
- [ ] `python -m pytest -q` passes
