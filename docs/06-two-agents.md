# Lesson 6: Two agents working together

Run `python -m app.ui.web`, open <http://127.0.0.1:8000> and send a problem.

## What happens

```
1. You          ──SendMessage──>  Request agent
2. Request agent   the model calls create_ticket                     (MCP)
3. Request agent ──SendMessage──>  Resolver agent                     (A2A)
4. Resolver agent  the model calls read_ticket                       (MCP)
5. Resolver agent  the model calls search_knowledge_base             (MCP)
6. Resolver agent  the model calls add_resolution                    (MCP)
7. Resolver agent ──completed Task + artifact──>  Request agent
8. Request agent  ──completed Task + artifact──>  You
```

The request agent is **both** an A2A server (step 1) and an A2A client (step 3).

## Each agent stands alone

| File | Request agent | Resolver agent |
|------|:-:|:-:|
| `agent.py`, its job | yes | yes |
| `task_lifecycle.py`, its Task states | yes | yes |
| `mcp_client.py`, its tool loop | yes | yes |
| `a2a_client.py`, calling another agent | yes | not needed |

Some code is repeated on purpose. Agents are separate programs, often owned by separate
teams, so changing one should never change the other. All they need to agree on is A2A.
Both use `a2a_protocol/server.py` to get onto the network.

## Sending structured data

The request agent sends two parts: text for people, and data for the program.

```json
"parts": [
  {"text": "Please resolve TICKET-001."},
  {"data": {"ticket_id": "TICKET-001"}}
]
```

The resolver reads the ticket ID from the data part, so it never has to guess it from a
sentence. The key is an agreement between these two agents, not part of A2A.

## When things fail

If the resolver's work raises an error, its Task ends as `TASK_STATE_FAILED` with the
reason. The request agent sees that, and its own Task fails too.

## The screen is not the protocol

Agents print progress lines (`shared/events.py`) that the web page animates. A2A does
not need them. The "On the wire" panel shows the actual A2A traffic.
