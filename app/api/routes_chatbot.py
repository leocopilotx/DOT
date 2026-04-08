from fastapi import APIRouter

from app.schemas.chatbot_schema import ChatRequest, ChatResponse
from app.services.chatbot_service import ChatbotService

router = APIRouter(prefix="/chatbot", tags=["chatbot"])
service = ChatbotService()


@router.post("/ask", response_model=ChatResponse)
def ask_chatbot(payload: ChatRequest) -> ChatResponse:
    # Keep endpoint logic minimal so policy checks, provider decisions, and fallbacks
    # remain in one service boundary instead of leaking into transport code.
    return service.ask(payload)
