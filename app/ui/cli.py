"""Run one help desk request in your terminal.

    python -m app.ui.cli "my wifi keeps dropping"
"""

import argparse
import asyncio
import queue
import sys
import threading
import uuid

from app.a2a_protocol.client import artifact_text, send
from app.shared.config import MODEL, REQUESTER, agent_url
from app.ui.launcher import check_model, start_agents, stop_agents


def show(event: dict):
    if event["type"] == "status":
        print(f"[{event['agent']}] {event['text']}")
    elif event["type"] == "mcp":
        print(f"[{event['agent']}] MCP tool {event['tool']}")
    elif event["type"] == "wire":
        print(f"[A2A] {event['sender']} -> {event['url']} ({event['request']['method']})")
    elif event["type"] == "error":
        print(f"[error] {event['text']}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("problem", nargs="?", default="my wifi keeps disconnecting during meetings")
    parser.add_argument("--model", default=MODEL)
    args = parser.parse_args()

    if problem := check_model(args.model):
        sys.exit(problem)

    events: queue.Queue = queue.Queue()
    processes = start_agents(events.put, args.model)
    outcome = {}

    def request():
        try:
            def report(event_type, context_id, **data):
                events.put({"type": event_type, **data})

            task = asyncio.run(send("You", agent_url(REQUESTER), args.problem, str(uuid.uuid4()), report=report))
            outcome["text"] = artifact_text(task)
        except Exception as error:
            outcome["text"] = f"Failed: {error}"

    try:
        print(f"Problem: {args.problem}\n")
        worker = threading.Thread(target=request, daemon=True)
        worker.start()
        while worker.is_alive() or not events.empty():
            try:
                show(events.get(timeout=0.3))
            except queue.Empty:
                pass
        print(f"\n{outcome['text']}")
    except KeyboardInterrupt:
        pass
    finally:
        stop_agents(processes)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
