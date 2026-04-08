# 06 - Semantic Search Design

## Purpose
Define the architecture and processing pipeline for semantic document search using embeddings and vector similarity.

## Scope
This document describes how documents are ingested, transformed into embeddings, indexed, and queried using FAISS.

---

## Overview

The semantic search system enables retrieving relevant documents based on meaning rather than exact keyword matching.

It consists of:
- Document ingestion
- Text chunking
- Embedding generation
- Vector indexing (FAISS)
- Similarity-based retrieval

---

## Data Sources

- Local text documents stored in `data/documents/`
- Small dataset suitable for local processing
- Each document is treated as a searchable knowledge source

---

## Processing Pipeline

### 1. Document Loading
- Read all `.txt` files from the data directory
- Lightly normalize whitespace before chunking to keep indexing stable

---

### 2. Text Chunking

Documents are split into smaller chunks to improve retrieval accuracy.

- Chunk size: 500 characters
- Overlap: 50 characters
- Each chunk maintains reference to its source document

Rationale:
- Improves semantic matching
- Avoids losing context in large documents

---

### 3. Embedding Generation

- Each chunk is converted into a vector embedding
- Uses OpenAI embeddings configured through environment variables
- If embeddings are unavailable, semantic retrieval is treated as unavailable
- Embeddings are generated once and reused

---

### 4. Vector Storage (FAISS)

- All embeddings are stored in a FAISS index
- Index is persisted locally in `vector_store/`
- Chunk metadata is persisted locally in `vector_store/index.json`
- Supports fast similarity search

Index rebuild commands:
- `python scripts/build_index.py`
- `python -m app.services.search_service`

---

## Query Flow

1. User sends query via `/api/search/`
2. Query is converted into embedding
3. FAISS performs nearest-neighbor similarity search
4. Top-K most similar chunks are retrieved
5. Results are ranked and returned

If metadata/index artifacts are missing or semantic retrieval cannot proceed, the API returns a controlled empty result payload:

```json
{
	"results": [],
	"mode": "semantic"
}

Lexical fallback policy:
- Disabled by default
- Allowed only as explicit contingency configuration
- Never the default retrieval mode
```

---

## Response Format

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
