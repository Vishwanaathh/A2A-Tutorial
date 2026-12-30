# Lesson 7: Giving agents tools with MCP

An agent needs a way to act. Here both act on one document, `data/helpdesk.md`.

## One MCP server each

| Server | Tools |
|--------|-------|
| `mcp_tools/request_server.py` | `read_document`, `create_ticket` |
| `mcp_tools/resolver_server.py` | `read_ticket`, `search_knowledge_base`, `add_resolution` |

Give each agent only the tools its job needs. The request agent has no tool that resolves
a ticket, so nothing the model says can make it do that.

## A tool is a function

```python
server = MCPServer("helpdesk-requests")

@server.tool()
def create_ticket(title: str, request: str) -> str:
    """Add a new open ticket and return its ID. title and request are plain text."""
    return document_store.create_ticket(title, request)

server.run("stdio")
```

The name, docstring and type hints become the description the model reads.

## The model chooses the tool

A model cannot run anything itself. It replies with the name and arguments of the call it
wants, and the agent runs it. This is the loop in each agent's `mcp_client.py`:

```python
for _ in range(MAX_STEPS):
    reply = await chat(messages, tools)            # 1. the model asks
    ...
    for wanted in reply["tool_calls"]:
        result = await client.call_tool(tool, arguments)      # 2. we run it
        messages.append({"role": "tool", "content": text})    # 3. it sees the result
```

`MAX_STEPS` stops a confused model looping forever. If the model never completes the
final tool, the Task fails.

## Small models and wording

The wording of prompts and tool descriptions matters a lot. With `qwen2.5:1.5b`, ticket
creation failed every time until the prompt said both arguments must be plain text,
because the model was sending an object. A small model can also write a poor answer even
when it picks the right tools: try asking about a broken coffee machine.

## Try a server on its own

```bash
python examples/06_mcp_client.py
```
