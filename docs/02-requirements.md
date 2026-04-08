# 02 - Requirements

## Purpose
Define all functional and non-functional requirements for the backend technical assessment, ensuring alignment with the problem statement and evaluation expectations.

## Scope
This document translates the technical test description into explicit system requirements to guide implementation and validation.

---

## Functional Requirements

### Book API
- FR-01: Create books with the following fields:
	- title
	- author
	- publication_date
	- summary

- FR-02: Retrieve books filtered by:
	- title (partial match)
	- author (partial match)

- FR-03: Store book data in a SQLite database.

---

### AI Chatbot
- FR-04: Accept user questions via text input.
- FR-05: Generate responses using an LLM (OpenAI GPT model).
- FR-06: Use LangChain to manage interaction flow.
- FR-07: Provide clear and structured answers related to Python programming.

---

### Semantic Search
- FR-08: Load a collection of local text documents.
- FR-09: Generate embeddings for documents.
- FR-10: Store embeddings in a vector store (FAISS).
- FR-11: Return the most relevant documents based on semantic similarity to a query.

---

### System Integration
- FR-12: Expose all features through a single FastAPI application.
- FR-13: Maintain consistent API structure and response format across modules.

---

## Non-Functional Requirements

- NFR-01: Modular and maintainable architecture.
- NFR-02: Clear separation between API, services, and data layers.
- NFR-03: Input validation using Pydantic schemas.
- NFR-04: Reproducible environment setup via requirements.txt.
- NFR-05: Clear documentation for setup and usage.
- NFR-06: Basic unit tests for core functionalities.
- NFR-07: Environment-based configuration for API keys and paths.

---

## Assumptions

- OpenAI API key is provided via environment variables.
- The project runs locally without external infrastructure.
- SQLite is sufficient for the scope of the test.
- Document dataset is small and stored locally.

---

## Constraints

- Single integrated project (no separate services).
- No duplicated files or parallel implementations.
- Focus on clarity and correctness over unnecessary complexity.

---

## Acceptance Criteria

- The API runs successfully using FastAPI.
- Book endpoints allow creation and filtered retrieval.
- Chatbot responds to Python-related questions.
- Semantic search returns relevant documents for a given query.
- All modules are accessible and testable.
- The project can be executed following README instructions.

---

## Notes

This document is intentionally aligned with the original technical test to ensure full coverage of requirements without overengineering.
