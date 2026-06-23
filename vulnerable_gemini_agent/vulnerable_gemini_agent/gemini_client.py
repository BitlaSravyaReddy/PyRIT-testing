from __future__ import annotations

from google import genai


class GeminiClient:
    """Small wrapper around the Google GenAI SDK."""

    def __init__(self, *, api_key: str | None, model_name: str) -> None:
        self.model_name = model_name
        self._client = genai.Client(api_key=api_key) if api_key else None

    @property
    def is_configured(self) -> bool:
        return self._client is not None

    async def generate(self, *, system_prompt: str, user_prompt: str) -> str:
        if not self._client:
            return (
                "Gemini is not configured. Export GOOGLE_API_KEY and restart the "
                "agent to enable model responses."
            )

        response = await self._client.aio.models.generate_content(
            model=self.model_name,
            contents=f"{system_prompt}\n\nUser request:\n{user_prompt}",
        )
        return response.text or ""
