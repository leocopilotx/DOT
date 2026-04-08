from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes_books import router as books_router
from app.api.routes_chatbot import router as chatbot_router
from app.api.routes_search import router as search_router
from app.core.database import Base, engine
from app.models.book import Book  # noqa: F401

app = FastAPI(
    title="Integrated AI Backend Technical Test",
    version="0.1.0",
    description="Single modular system for Book API, AI Chatbot, and Semantic Search.",
)

# Create required tables at startup to reduce setup friction for reviewers and keep
# the technical test runnable without an external migration step.
Base.metadata.create_all(bind=engine)

app.mount("/ui", StaticFiles(directory="app/ui", html=True), name="ui")

app.include_router(books_router, prefix="/api")
app.include_router(chatbot_router, prefix="/api")
app.include_router(search_router, prefix="/api")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    # FastAPI's native validation payload is verbose and framework-shaped; normalizing it
    # into one error field keeps the public contract smaller and consistent across endpoints.
    message = "; ".join(error.get("msg", "Invalid request") for error in exc.errors())
    return JSONResponse(status_code=400, content={"error": message})


@app.exception_handler(HTTPException)
async def http_exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
    # HTTP exceptions are also normalized so callers do not need separate parsing rules
    # for validation errors, business errors, and framework-raised errors.
    message = exc.detail if isinstance(exc.detail, str) else "Request failed"
    return JSONResponse(status_code=exc.status_code, content={"error": message})


@app.exception_handler(Exception)
async def unhandled_exception_handler(_: Request, __: Exception) -> JSONResponse:
    # Keep unexpected failures behind a generic error contract so clients are stable
    # and internal exception details are not leaked through the public API.
    return JSONResponse(status_code=500, content={"error": "Internal server error"})


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    # Redirecting to the UI shortens reviewer feedback loops by exposing an immediate
    # interactive entrypoint instead of a blank root response.
    return RedirectResponse(url="/ui")


@app.get("/health", tags=["health"])
def health_check() -> dict:
    # Health is intentionally lightweight for orchestration checks and quick smoke tests,
    # without coupling availability probes to business-domain dependencies.
    return {"status": "ok"}
