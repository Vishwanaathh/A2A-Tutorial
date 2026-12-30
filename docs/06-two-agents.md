# Lesson 6: Two agents working together

Run `python -m app.ui.web`, open <http://127.0.0.1:8000> and send a problem.

## What happens

```
1. You          ──SendMessage──>  Request agent
2. Request agent   rewrites the problem with the model
3. Request agent   create_ticket                        (MCP)
4. Request agent ──SendMessage──>  Resolver agent        (A2A)
5. Resolver agent  read_ticket, search_knowledge_base   (MCP)
6. Resolver agent  writes a short resolution with the model
7. Resolver agent  add_resolution                       (MCP)
8. Resolver agent ──completed Task + artifact──>  Request agent
9. Request agent  ──completed Task + artifact──>  You
```

The request agent is **both** an A2A server (step 1) and an A2A client (step 4).

## One server, two agents

`a2a_protocol/server.py` holds the networking and `a2a_protocol/task_agent.py` holds the Task lifecycle.
So each agent file contains only its own job, in one `work` method.

## Sending structured data

The request agent sends two parts: text for people, and data for the program.

```json
"parts": [
  {"text": "Please resolve TICKET-001."},
  {"data": {"ticket_id": "TICKET-001", "original_problem": "my wifi keeps dropping"}}
]
```

The resolver reads the ticket ID from the data part, so it never has to guess it from a
sentence. The keys are an agreement between these two agents, not part of A2A.

## When things fail

If the resolver's work raises an error, its Task ends as `TASK_STATE_FAILED` with the
reason. The request agent sees that, and its own Task fails too.

If no help article matches, that is not a failure: the ticket is marked `Escalated`.
Try "the coffee machine is broken".

## The screen is not the protocol

Agents print progress lines (`shared/events.py`) that the web page displays. A2A does not need
them. The "On the wire" panel shows the actual A2A traffic.
