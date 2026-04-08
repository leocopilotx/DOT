# 07 - Testing Strategy

## Purpose
Define how the backend system will be validated to ensure correctness, reliability, and consistency across all modules.

## Scope
This document outlines testing levels, priorities, tools, and validation criteria for the Book API, Chatbot, and Semantic Search components.

---

## Testing Levels

### API Integration Tests
- Validate endpoint behavior
- Check request/response structure
- Ensure proper status codes

---

### End-to-End Tests (Basic)
- Validate full flow from request to response
- Ensure integration between layers works as expected

---

## Module Testing Strategy

### Book API

Test cases:
- Create book with valid data
- Reject invalid payload (missing fields, wrong types)
- Retrieve books with author filter
- Validate schema fields: `title`, `author`, `publication_date`, `summary`

---

### Chatbot

Test cases:
- Handle whitespace-only question with deterministic message
- Reject non-Python questions with deterministic message
- Return structured response with exact `answer` contract
- Keep tests deterministic by mocking the provider boundary for the success-path contract test

---

### Semantic Search

Test cases:
- Accept valid query + `top_k`
- Return deterministic response structure
- Validate result object fields: `document`, `content`, `score`
- Return `{"results": []}` when semantic artifacts are unavailable
- Ensure lexical fallback is not used in normal semantic operation

---

## Tooling

- `python -m pytest -q` for test execution
- `fastapi.testclient` for API testing
- No external provider dependency required for contract-level tests

---

## Validation Criteria

- All endpoints return expected status codes
- Response schemas match defined contracts
- No runtime errors during normal operation
- Edge cases are handled gracefully

---

## Quality Gates

- All tests must pass before delivery
- No broken endpoints
- Consistent response structure across modules

---

## Limitations

- No performance testing required
- No load testing required
- LLM responses may be mocked to ensure deterministic tests

---

## Notes

The testing strategy focuses on ensuring reliability of core functionality while keeping implementation simple and aligned with the scope of the technical assessment.
