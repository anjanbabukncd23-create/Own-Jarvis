import os
from typing import List, Dict, Any

import httpx


class LLMClient:
    """
    Minimal wrapper around a self-hosted LLM API.

    By default this assumes an Ollama-compatible server listening on
    OLLAMA_BASE_URL (e.g. http://localhost:11434) and exposes a /api/chat
    endpoint. You can swap this out for llama.cpp or another local server
    by editing the `generate` method only.

    For classroom use, if the LLM server is not reachable, we fall back to a
    very small rule-based responder so the rest of the stack can be tested
    without extra setup.
    """

    def __init__(self) -> None:
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model = os.getenv("LLM_MODEL", "llama3")

    async def _fallback(self, messages: List[Dict[str, str]]) -> str:
        """Deterministic, non-ML fallback reply."""
        last_user = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                last_user = m.get("content", "")
                break

        if not last_user:
            return "I'm online, but I didn't receive a question."

        # Extremely simple behaviour to avoid looking like a real model.
        trimmed = last_user.strip()
        if len(trimmed) > 180:
            trimmed = trimmed[:180] + "..."
        return f"(Demo mode) You said: \"{trimmed}\". A real self-hosted LLM would answer more intelligently here."

    async def generate(self, messages: List[Dict[str, str]]) -> str:
        """
        Send a list of chat messages to the local LLM and return the reply.

        messages: [{"role": "system"|"user"|"assistant", "content": "..."}, ...]
        """
        url = f"{self.base_url.rstrip('/')}/api/chat"
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "stream": False,
        }

        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(url, json=payload)
                resp.raise_for_status()
                data = resp.json()
            # Ollama returns {"message": {"role": "assistant", "content": "..."}, ...}
            message = data.get("message") or {}
            content = str(message.get("content", "")).strip()
            if content:
                return content
        except Exception:
            # Fall back to a simple deterministic responder.
            return await self._fallback(messages)

        return await self._fallback(messages)

