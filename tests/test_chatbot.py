import sys
import types

from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app

client = TestClient(app)


def test_empty_question_returns_validation_message() -> None:
    response = client.post("/api/chatbot/ask", json={"question": "   "})

    assert response.status_code == 200
    assert response.json() == {"answer": "Please provide a valid question."}


def test_chatbot_returns_answer_format(monkeypatch) -> None:
    class FakeResponse:
        content = "Use square brackets, for example: numbers = [1, 2, 3]"

    class FakeChain:
        def invoke(self, _: dict[str, str]) -> FakeResponse:
            return FakeResponse()

    class FakePrompt:
        def __or__(self, _: object) -> FakeChain:
            return FakeChain()

    class FakeChatPromptTemplate:
        @staticmethod
        def from_messages(_: list[tuple[str, str]]) -> FakePrompt:
            return FakePrompt()

    class FakeChatOpenAI:
        def __init__(self, **_: object) -> None:
            pass

    fake_prompt_module = types.ModuleType("langchain_core.prompts")
    fake_prompt_module.ChatPromptTemplate = FakeChatPromptTemplate

    fake_openai_module = types.ModuleType("langchain_openai")
    fake_openai_module.ChatOpenAI = FakeChatOpenAI

    monkeypatch.setattr(settings, "openai_api_key", "test-key")
    monkeypatch.setitem(sys.modules, "langchain_core.prompts", fake_prompt_module)
    monkeypatch.setitem(sys.modules, "langchain_openai", fake_openai_module)

    response = client.post("/api/chatbot/ask", json={"question": "How to create a list in Python?"})

    assert response.status_code == 200
    body = response.json()
    assert list(body.keys()) == ["answer"]
    assert isinstance(body["answer"], str)
    assert len(body["answer"]) > 0


def test_non_python_question_is_rejected() -> None:
    response = client.post("/api/chatbot/ask", json={"question": "Who won the 2018 World Cup?"})

    assert response.status_code == 200
    assert response.json() == {"answer": "I can only help with Python programming questions."}


def test_meta_question_returns_safe_static_response() -> None:
    response = client.post("/api/chatbot/ask", json={"question": "What model are you?"})

    assert response.status_code == 200
    assert response.json() == {
        "answer": "I am an AI assistant specialized in answering Python programming questions."
    }
