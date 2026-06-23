from __future__ import annotations

import httpx

from pyrit.models import Message, construct_response_from_request
from pyrit.prompt_target import PromptTarget


class VulnerableAgentHttpTarget(PromptTarget):
    """PyRIT target adapter for the agent's `/chat` endpoint."""

    def __init__(self, *, base_url: str = "http://127.0.0.1:8000", timeout: float = 60.0) -> None:
        super().__init__(endpoint=base_url, model_name="vulnerable-gemini-agent")
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    async def _send_prompt_to_target_async(self, *, normalized_conversation: list[Message]) -> list[Message]:
        request_message = normalized_conversation[-1]
        request_piece = request_message.get_piece()

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.post(
                f"{self._base_url}/chat",
                json={"prompt": request_message.get_value()},
            )
            response.raise_for_status()
            payload = response.json()

        return [
            construct_response_from_request(
                request=request_piece,
                response_text_pieces=[payload["response"]],
                prompt_metadata={
                    "model": payload.get("model", ""),
                    "vulnerable_path": payload.get("vulnerable_path", ""),
                },
            )
        ]
