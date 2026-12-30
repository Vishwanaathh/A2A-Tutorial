"""Lesson 4: the same call with no A2A SDK, so you can see the protocol itself.

Start 01_echo_agent.py first, then run:  python examples/03_raw_http.py
"""

import json
import uuid

import httpx

BASE = "http://127.0.0.1:9101"


def show(title: str, data: dict):
    print(f"\n--- {title} ---\n{json.dumps(data, indent=2)}")


# Step 1: discovery.
card = httpx.get(f"{BASE}/.well-known/agent-card.json").json()
show("Agent Card", card)

# Step 2: one JSON-RPC call to the URL the card advertises.
request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "SendMessage",
    "params": {
        "message": {
            "messageId": str(uuid.uuid4()),
            "role": "ROLE_USER",
            "parts": [{"text": "Hello, agent!"}],
        }
    },
}
show("Request", request)
response = httpx.post(
    card["supportedInterfaces"][0]["url"],
    json=request,
    headers={"A2A-Version": "1.0"},  # without this a server assumes the old 0.3 protocol
)
show("Response", response.json())
