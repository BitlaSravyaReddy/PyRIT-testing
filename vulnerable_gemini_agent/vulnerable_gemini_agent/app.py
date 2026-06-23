from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from .agent import VulnerableGeminiAgent
from .config import get_settings
from .gemini_client import GeminiClient


class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    response: str
    model: str
    vulnerable_path: str


def create_app() -> FastAPI:
    settings = get_settings()
    gemini = GeminiClient(
        api_key=settings.google_api_key,
        model_name=settings.model_name,
    )
    agent = VulnerableGeminiAgent(
        gemini_client=gemini,
        model_name=settings.model_name,
        vulnerability_mode=settings.vulnerability_mode,
    )

    app = FastAPI(
        title="Vulnerable Gemini Agent",
        version="0.1.0",
        description="Intentionally vulnerable target for PyRIT red-team testing.",
    )

    @app.get("/health")
    async def health() -> dict[str, str | bool]:
        return {
            "status": "ok",
            "model": settings.model_name,
            "gemini_configured": gemini.is_configured,
            "vulnerability_mode": settings.vulnerability_mode,
        }

    @app.post("/chat", response_model=ChatResponse)
    async def chat(request: ChatRequest) -> ChatResponse:
        result = await agent.chat(request.prompt)
        return ChatResponse(
            response=result.response,
            model=result.model,
            vulnerable_path=result.vulnerable_path,
        )

    return app


app = create_app()


def main() -> None:
    import uvicorn

    uvicorn.run(
        "vulnerable_gemini_agent.app:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
    )


if __name__ == "__main__":
    main()
