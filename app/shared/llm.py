"""One function to ask the local model a question through Ollama."""

import re

import httpx

from app.shared.config import MODEL, OLLAMA_URL


async def ask(system: str, prompt: str) -> str:
    async with httpx.AsyncClient(timeout=300) as http:
        response = await http.post(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model": MODEL,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
                "stream": False,
                "options": {"temperature": 0.2, "num_predict": 150},
            },
        )
        response.raise_for_status()
    reply = response.json()["message"]["content"]
    # Small models like to add Markdown headings and list markers; we want plain text.
    reply = re.sub(r"^\s*(#+|[-*]|\d+\.)\s+|\*\*|#+|\b(ACTION-\d+|Resolution):", "", reply, flags=re.M)
    return " ".join(reply.split())
