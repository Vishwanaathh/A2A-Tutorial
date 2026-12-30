# Lesson 7: Giving agents tools with MCP

An agent needs a way to act. Here both act on one document, `data/helpdesk.md`.

## One MCP server each

| Server | Tools | Can it resolve tickets? |
|--------|-------|-------------------------|
| `mcp_tools/request_server.py` | `read_document`, `create_ticket` | No |
| `mcp_tools/resolver_server.py` | `read_ticket`, `search_knowledge_base`, `add_resolution` | Yes |

Give each agent only the tools its job needs. The request agent has no tool that resolves
a ticket, so no bug or odd model output in it can do that.

## A tool is a function

```python
server = MCPServer("helpdesk-requests")

@server.tool()
def create_ticket(title: str, request: str) -> str:
    """Add a new open ticket to the document and return its ID."""
    return document_store.create_ticket(title, request)

server.run("stdio")
```

The name, docstring and type hints become the description other programs see.

## Calling it

The agent starts the server as a child process and talks to it over standard input and
output. Try it without any agent:

```bash
python examples/06_mcp_client.py
```

## Who decides which tool to call?

In this tutorial, **the agent's code does**, in a fixed order. The model only writes text.
This is predictable and works with a very small model.

The other design is to hand the tool list to the model and let it choose. That is more
flexible, but needs a model that calls tools reliably, and limits on what it may do.

## Changing a document safely

- Text is reduced to one line before writing, so input cannot add fake headings.
- The file is replaced in one step, so no reader sees half of it.
- One request runs at a time in the web app. With many at once you would need a lock or
  a database, or two tickets could get the same number.
