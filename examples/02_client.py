"""Lesson 3: call the echo agent with the A2A SDK client.

Start 01_echo_agent.py first, then run:  python examples/02_client.py
"""

import asyncio

from a2a.client import ClientConfig, create_client
from a2a.helpers import get_stream_response_text, new_text_message
from a2a.types import Role, SendMessageRequest


async def main():
    # create_client downloads the Agent Card and picks a transport from it.
    client = await create_client("http://127.0.0.1:9101", ClientConfig(streaming=False))
    message = new_text_message("Hello, agent!", role=Role.ROLE_USER)
    async for response in client.send_message(SendMessageRequest(message=message)):
        print(get_stream_response_text(response))
    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
