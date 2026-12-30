"""The user's side of A2A: send a problem to the request agent. Used by web.py and cli.py."""

import json

import httpx
from a2a.client import ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest


async def send_problem(url: str, problem: str, context_id: str, report) -> str:
    """Return the text of the finished Task's artifact."""
    wire = {}

    async def record(response: httpx.Response):
        if response.request.method == "POST":
            await response.aread()
            wire["request"] = json.loads(response.request.content)
            wire["response"] = response.json()

    async with httpx.AsyncClient(timeout=600, event_hooks={"response": [record]}) as http:
        client = await create_client(url, ClientConfig(streaming=False, httpx_client=http))
        message = new_text_message(problem, context_id=context_id, role=Role.ROLE_USER)
        async for _ in client.send_message(SendMessageRequest(message=message)):
            pass

    report("wire", context_id, sender="You", url=url, **wire)
    if "error" in wire["response"]:
        raise RuntimeError(wire["response"]["error"].get("message", "A2A error"))
    task = wire["response"]["result"]["task"]
    if task["status"]["state"] != "TASK_STATE_COMPLETED":
        raise RuntimeError(f"The task ended as {task['status']['state']}")
    return task["artifacts"][0]["parts"][0]["text"]
