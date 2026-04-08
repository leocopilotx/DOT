from fastapi.testclient import TestClient

import app.services.search_service as search_module
from app.main import app

client = TestClient(app)


def test_search_returns_valid_structure(monkeypatch) -> None:
    records = [
        {"document": "sample_doc_1.txt", "content": "Machine learning enables pattern discovery."},
        {"document": "sample_doc_2.txt", "content": "Books can cover AI fundamentals."},
    ]

    def fail_if_lexical_called(*_: object, **__: object) -> list[tuple[int, float]]:
        raise AssertionError("Lexical fallback should not be used during normal semantic retrieval")

    # Re-route API dependencies through deterministic test doubles.
    monkeypatch.setattr(search_module.settings, "search_enable_lexical_fallback", False)
    monkeypatch.setattr(search_module, "_load_metadata", lambda _: records)
    monkeypatch.setattr(search_module, "_rank_records_semantic", lambda **_: [(0, 0.97)])
    monkeypatch.setattr(search_module, "_rank_records_lexical", fail_if_lexical_called)

    response = client.post("/api/search/", json={"query": "machine learning basics", "top_k": 3})

    assert response.status_code == 200
    body = response.json()
    assert list(body.keys()) == ["results", "mode"]
    assert body["mode"] == "semantic"
    assert isinstance(body["results"], list)
    assert len(body["results"]) == 1
    result = body["results"][0]
    assert set(result.keys()) == {"document", "content", "score"}
    assert isinstance(result["document"], str)
    assert isinstance(result["content"], str)
    assert isinstance(result["score"], float)


def test_semantic_failure_does_not_auto_fallback(monkeypatch) -> None:
    records = [{"document": "sample_doc_1.txt", "content": "Neural networks and representation learning."}]

    def fail_if_lexical_called(*_: object, **__: object) -> list[tuple[int, float]]:
        raise AssertionError("Lexical fallback must not run when fallback is disabled")

    monkeypatch.setattr(search_module.settings, "search_enable_lexical_fallback", False)
    monkeypatch.setattr(search_module, "_load_metadata", lambda _: records)
    monkeypatch.setattr(
        search_module,
        "_rank_records_semantic",
        lambda **_: (_ for _ in ()).throw(RuntimeError("FAISS index not available")),
    )
    monkeypatch.setattr(search_module, "_rank_records_lexical", fail_if_lexical_called)

    response = client.post("/api/search/", json={"query": "machine learning basics", "top_k": 3})

    assert response.status_code == 200
    assert response.json() == {"results": [], "mode": "semantic"}


def test_fallback_only_on_forced_semantic_failure(monkeypatch) -> None:
    records = [{"document": "sample_doc_2.txt", "content": "Keyword fallback can rescue availability."}]

    monkeypatch.setattr(search_module.settings, "search_enable_lexical_fallback", True)
    monkeypatch.setattr(search_module, "_load_metadata", lambda _: records)
    monkeypatch.setattr(
        search_module,
        "_rank_records_semantic",
        lambda **_: (_ for _ in ()).throw(RuntimeError("Semantic search requires embeddings but none are available")),
    )
    monkeypatch.setattr(search_module, "_rank_records_lexical", lambda **_: [(0, 1.0)])

    response = client.post("/api/search/", json={"query": "availability", "top_k": 3})

    assert response.status_code == 200
    assert response.json() == {
        "results": [
            {
                "document": "sample_doc_2.txt",
                "content": "Keyword fallback can rescue availability.",
                "score": 1.0,
            }
        ],
        "mode": "fallback",
    }
