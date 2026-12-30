"""Lesson 5: watch a Task move through its states.

Start 04_task_agent.py first, then run:  python examples/05_streaming_client.py
"""

import asyncio

from a2a.client import ClientConfig, create_client
from a2a.helpers import get_artifact_text, new_text_message
from a2a.types import Role, SendMessageRequest, TaskState


async def main():
    client = await create_client("http://127.0.0.1:9102", ClientConfig(streaming=True))
    message = new_text_message("the quick brown fox jumps", role=Role.ROLE_USER)
    async for event in client.send_message(SendMessageRequest(message=message)):
        kind = event.WhichOneof("payload")
        if kind == "task":
            print("task created  :", TaskState.Name(event.task.status.state))
        elif kind == "status_update":
            print("status update :", TaskState.Name(event.status_update.status.state))
        elif kind == "artifact_update":
            print("artifact      :", get_artifact_text(event.artifact_update.artifact))
    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
