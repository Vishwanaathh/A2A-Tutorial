"""Settings. Override them with environment variables or a .env file."""

import os
from pathlib import Path

_env_file = Path(__file__).resolve().parents[2] / ".env"
if _env_file.exists():
    for _line in _env_file.read_text(encoding="utf-8").splitlines():
        if "=" in _line and not _line.lstrip().startswith("#"):
            _key, _value = _line.split("=", 1)
            os.environ.setdefault(_key.strip(), _value.strip())

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
ROOT = Path(__file__).resolve().parents[2]
MODEL = os.getenv("A2A_MODEL", "qwen2.5:1.5b")
WEB_PORT = int(os.getenv("WEB_PORT", "8000"))

REQUESTER = {
    "name": "Request agent",
    "module": "app.agents.request_agent.agent",
    "port": int(os.getenv("REQUEST_AGENT_PORT", "9001")),
    "description": "Turns your problem into a help desk ticket and gets it resolved.",
}
RESOLVER = {
    "name": "Resolver agent",
    "module": "app.agents.resolver_agent.agent",
    "port": int(os.getenv("RESOLVER_AGENT_PORT", "9002")),
    "description": "Gives a simple resolution to a ticket using the knowledge base.",
}
AGENTS = [REQUESTER, RESOLVER]


def agent_url(agent: dict) -> str:
    return f"http://127.0.0.1:{agent['port']}"
