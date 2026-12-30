"""How agents tell the terminal and web front ends what they are doing.

Each event is one line of JSON after "@@ " on standard output. This is for the
screen only and is not part of A2A or MCP.
"""

import json


def emit(event_type: str, context_id: str, **data):
    print("@@ " + json.dumps({"type": event_type, "context_id": context_id, **data}), flush=True)
