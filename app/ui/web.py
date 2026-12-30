"""The web interface.  Run  python -m app.ui.web  and open http://127.0.0.1:8000

This server is not an A2A agent. It starts the two agents, sends the first one a
problem to the request agent over A2A, and shows the browser what they report.
"""

import asyncio
import contextlib
import threading
import uuid
from pathlib import Path

import httpx
import uvicorn
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from app.a2a_protocol.client import artifact_text, send
from app.shared.config import AGENTS, MODEL, REQUESTER, WEB_PORT, agent_url
from app.ui.launcher import check_model, start_agents, stop_agents

from app.mcp_tools import document_store  # to show and reset the document

STATIC = Path(__file__).with_name("static")

# State for the one request on screen.
events: list[dict] = []
current = {"context_id": None, "running": False}
background: set[asyncio.Task] = set()
lock = threading.Lock()


def record(event: dict):
    with lock:
        if event.pop("context_id", None) != current["context_id"]:
            return  # left over from an earlier request
        if event["type"] == "done":
            current["running"] = False
        events.append(event)


async def index(request: Request):
    return FileResponse(STATIC / "index.html")


async def agents(request: Request):
    async with httpx.AsyncClient(timeout=5) as http:
        cards = [(await http.get(f"{agent_url(a)}/.well-known/agent-card.json")).json() for a in AGENTS]
    return JSONResponse({"model": MODEL, "problem": check_model(), "cards": cards})


def report(event_type: str, context_id: str, **data):
    record({"type": event_type, "context_id": context_id, **data})


async def run_request(problem: str, context_id: str):
    """Play the user's part: send the problem to the request agent over A2A."""
    try:
        task = await send("Web app", agent_url(REQUESTER), problem, context_id, report=report)
        report("result", context_id, text=artifact_text(task))
    except Exception as error:
        report("error", context_id, text=str(error))
    report("done", context_id)


def is_json(request: Request) -> bool:
    # Requiring JSON stops other websites from posting here with a plain form.
    return request.headers.get("content-type", "").split(";")[0] == "application/json"


async def start(request: Request):
    if not is_json(request):
        return JSONResponse({"error": "Send JSON"}, status_code=415)
    problem = str((await request.json()).get("problem", "")).strip()[:500]
    if not problem:
        return JSONResponse({"error": "Describe your problem first"}, status_code=400)
    if trouble := check_model():
        return JSONResponse({"error": trouble}, status_code=503)

    with lock:
        if current["running"]:
            return JSONResponse({"error": "A request is already running"}, status_code=409)
        current.update(context_id=str(uuid.uuid4()), running=True)
        events.clear()
    task = asyncio.create_task(run_request(problem, current["context_id"]))
    background.add(task)
    task.add_done_callback(background.discard)
    return JSONResponse({"context_id": current["context_id"]})


async def get_document(request: Request):
    return JSONResponse({"text": document_store.read()})


async def reset_document(request: Request):
    if not is_json(request):
        return JSONResponse({"error": "Send JSON"}, status_code=415)
    if current["running"]:
        return JSONResponse({"error": "Wait for the request to finish"}, status_code=409)
    document_store.reset()
    return JSONResponse({"ok": True})


async def get_events(request: Request):
    """The browser polls this, saying how many events it has already seen."""
    after = int(request.query_params.get("after", 0))
    with lock:
        return JSONResponse({
            "context_id": current["context_id"],
            "running": current["running"],
            "events": events[after:],
        })


@contextlib.asynccontextmanager
async def lifespan(app: Starlette):
    processes = start_agents(record)
    print(f"Open http://127.0.0.1:{WEB_PORT}  (Ctrl+C to stop)")
    try:
        yield
    finally:
        stop_agents(processes)


app = Starlette(
    lifespan=lifespan,
    middleware=[Middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])],
    routes=[
        Route("/", index),
        Route("/api/agents", agents),
        Route("/api/start", start, methods=["POST"]),
        Route("/api/document", get_document),
        Route("/api/reset", reset_document, methods=["POST"]),
        Route("/api/events", get_events),
        Mount("/static", StaticFiles(directory=STATIC)),
    ],
)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=WEB_PORT, log_level="warning")
