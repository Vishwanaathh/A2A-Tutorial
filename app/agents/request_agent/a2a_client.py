"""The request agent's A2A client: hands a ticket to the resolver agent."""

import json

import httpx
from a2a.client import ClientConfig, create_client
from a2a.helpers import new_data_part, new_message, new_text_part
from a2a.types import Role, SendMessageRequest

from app.shared.events import emit


async def ask_resolver(url: str, ticket_id: str, context_id: str) -> str:
    """Send the ticket, wait for the Task to finish, and return its artifact text."""
    wire = {}

    async def record(response: httpx.Response):  # keep the raw JSON to show learners
        if response.request.method == "POST":
            await response.aread()
            wire["request"] = json.loads(response.request.content)
            wire["response"] = response.json()

    async with httpx.AsyncClient(timeout=600, event_hooks={"response": [record]}) as http:
        client = await create_client(url, ClientConfig(streaming=False, httpx_client=http))
        parts = [new_text_part(f"Please resolve {ticket_id}."), new_data_part({"ticket_id": ticket_id})]
        message = new_message(parts, context_id=context_id, role=Role.ROLE_USER)
        async for _ in client.send_message(SendMessageRequest(message=message)):
            pass

    emit("wire", context_id, sender="Request agent", url=url, **wire)
    if "error" in wire["response"]:
        raise RuntimeError(wire["response"]["error"].get("message", "A2A error"))
    task = wire["response"]["result"]["task"]
    if task["status"]["state"] != "TASK_STATE_COMPLETED":
        raise RuntimeError(f"The resolver's task ended as {task['status']['state']}")
    return task["artifacts"][0]["parts"][0]["text"]
