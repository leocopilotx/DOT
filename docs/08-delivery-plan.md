# 08 - Delivery Plan

## Purpose
Define a predictable, low-friction evaluation path for final hiring review.

## Scope
This plan covers run instructions, validation sequence, expected outcomes, and delivery readiness criteria.

---

## Delivery Artifact

One integrated repository containing:
- FastAPI application
- tests
- sample search corpus
- vector artifacts
- documentation

No split services, no duplicate implementations, no alternative project versions.

---

## Reviewer Execution Path

1. Clone and enter repo
```bash
git clone <repo-url>
cd DOT
```

2. Create virtual environment
- Windows PowerShell:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```
- Linux/macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Configure environment file
- Windows:
```powershell
copy .env.example .env
```
- Linux/macOS:
```bash
cp .env.example .env
```

Set:
```env
OPENAI_API_KEY=your_key_here
```
Optional (defaults shown in code):
```env
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
SEARCH_ENABLE_LEXICAL_FALLBACK=false
```

5. Start API
```bash
uvicorn app.main:app --reload
```

6. Open evaluator entry points
- Swagger: http://127.0.0.1:8000/docs
- Chatbot UI: http://127.0.0.1:8000/ui

7. Run tests
```bash
python -m pytest -q
```

8. Rebuild semantic search index when needed
```bash
python scripts/build_index.py
```
or
```bash
python -m app.services.search_service
```

---

## Acceptance Checklist

- `GET /health` returns `{"status":"ok"}`
- `POST /api/books/` and `GET /api/books/` follow the exact book schema fields
- `POST /api/chatbot/ask` always returns `{"answer": "..."}`
- `POST /api/search/` always returns `results[]` with `document`, `content`, `score`
- Validation errors are normalized as `{"error": "..."}` with status `400`
- Semantic search index can be rebuilt with the documented commands above
- Tests pass locally with `python -m pytest -q`

---

## Delivery Quality Bar

The repository is considered delivery-ready when:
1. Runtime instructions execute without interpretation
2. API contracts are consistent across code, docs, and tests
3. AI/search behavior remains deterministic and contract-stable during evaluation
4. Documentation is concrete and reviewer-oriented
