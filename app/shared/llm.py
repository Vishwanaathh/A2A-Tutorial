"""Send a conversation and a list of tools to the local model through Ollama."""

import httpx

from app.shared.config import MODEL, OLLAMA_URL


async def chat(messages: list[dict], tools: list[dict]) -> dict:
    """Return the model's reply message, which may contain tool_calls."""
    async with httpx.AsyncClient(timeout=300) as http:
        response = await http.post(
            f"{OLLAMA_URL}/api/chat",
            json={"model": MODEL, "messages": messages, "tools": tools, "stream": False,
                  "options": {"temperature": 0.1}},
        )
        response.raise_for_status()
    return response.json()["message"]
