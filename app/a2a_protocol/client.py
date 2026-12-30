"""Send one A2A message, wait for the reply, and record what went over the wire."""

import json

import httpx
from a2a.client import ClientConfig, create_client
from a2a.helpers import new_data_part, new_message, new_text_part
from a2a.types import Role, SendMessageRequest

from app.shared.events import emit


async def send(sender: str, url: str, text: str, context_id: str, data: dict | None = None,
               report=emit) -> dict:
    """Return the finished Task as JSON. Raise if the other agent failed."""
    wire = {}

    async def record(response: httpx.Response):
        if response.request.method == "POST":
            await response.aread()
            wire["request"] = json.loads(response.request.content)
            wire["response"] = response.json()

    parts = [new_text_part(text)]
    if data:
        parts.append(new_data_part(data))

    async with httpx.AsyncClient(timeout=600, event_hooks={"response": [record]}) as http:
        client = await create_client(url, ClientConfig(streaming=False, httpx_client=http))
        message = new_message(parts, context_id=context_id, role=Role.ROLE_USER)
        async for _ in client.send_message(SendMessageRequest(message=message)):
            pass

    report("wire", context_id, sender=sender, url=url, **wire)
    if "error" in wire["response"]:
        raise RuntimeError(wire["response"]["error"].get("message", "A2A error"))
    task = wire["response"]["result"]["task"]
    if task["status"]["state"] != "TASK_STATE_COMPLETED":
        reason = task["status"].get("message", {}).get("parts", [{}])[0].get("text", "")
        raise RuntimeError(f"Task ended as {task['status']['state']}. {reason}")
    return task


def artifact_text(task: dict) -> str:
    return "\n".join(part["text"] for artifact in task["artifacts"] for part in artifact["parts"] if "text" in part)
