"""Start the two agent processes and collect the events they report."""

import json
import os
import socket
import subprocess
import sys
import threading
import time
from typing import Callable

import httpx

from app.shared.config import AGENTS, MODEL, ROOT, agent_url


def check_model(model: str = MODEL) -> str | None:
    """Return a helpful message if Ollama or the model is missing, else None."""
    from app.shared.config import OLLAMA_URL

    try:
        models = httpx.get(f"{OLLAMA_URL}/api/tags", timeout=3).json()["models"]
    except (httpx.HTTPError, KeyError, ValueError):
        return "Cannot reach Ollama. Start it, then try again."
    if model not in [m["name"] for m in models]:
        return f"Model {model!r} is not downloaded. Run: ollama pull {model}"
    return None


def start_agents(on_event: Callable[[dict], None], model: str = MODEL) -> list[subprocess.Popen]:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "A2A_MODEL": model}
    for agent in AGENTS:  # otherwise we would silently talk to an older run
        with socket.socket() as probe:
            if probe.connect_ex(("127.0.0.1", agent["port"])) == 0:
                raise RuntimeError(f"Port {agent['port']} is in use. Is the project already running?")
    processes = []

    def read(process: subprocess.Popen):
        for line in process.stdout:
            if line.startswith("@@ "):
                on_event(json.loads(line[3:]))
            else:
                print(line, end="", file=sys.stderr)  # tracebacks and warnings

    for agent in AGENTS:
        process = subprocess.Popen(
            [sys.executable, "-m", agent["module"]], cwd=ROOT,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env,
            text=True, encoding="utf-8", errors="replace",
        )
        processes.append(process)
        threading.Thread(target=read, args=(process,), daemon=True).start()

    try:
        for agent, process in zip(AGENTS, processes):
            _wait_until_up(agent, process)
    except RuntimeError:
        stop_agents(processes)
        raise
    return processes


def _wait_until_up(agent: dict, process: subprocess.Popen):
    for _ in range(100):
        if process.poll() is not None:
            break
        try:
            httpx.get(f"{agent_url(agent)}/.well-known/agent-card.json", timeout=1).raise_for_status()
            time.sleep(0.2)
            if process.poll() is None:  # otherwise something else owns the port
                return
        except httpx.HTTPError:
            time.sleep(0.2)
    raise RuntimeError(f"{agent['name']} did not start. Is port {agent['port']} already in use?")


def stop_agents(processes: list[subprocess.Popen]):
    for process in processes:
        process.terminate()
