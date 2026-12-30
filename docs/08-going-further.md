# Lesson 8: Going further

## Before using this for real

| Area | What is missing here |
|------|----------------------|
| Authentication | Declare `securitySchemes` in the card and check credentials on every request. |
| Encryption | Serve over HTTPS. |
| Trust | Treat another agent's replies as untrusted input. |
| Storage | Replace `InMemoryTaskStore`, which forgets everything on restart. |
| Long jobs | Use streaming, `GetTask` or push notifications instead of one long request. |
| Concurrency | Lock the document or use a database. |
| Limits | Cap message sizes, and how many times agents may call each other. |

## Exercises

1. **Add an article.** Add a knowledge base entry to the template and reset the document.
2. **Ask for more.** If the problem is too vague, end the resolver's task with
   `TASK_STATE_INPUT_REQUIRED` and a question.
3. **Stream progress.** Set `streaming=True` and show the resolver's states live.
4. **A third agent.** Add a reviewer that checks each resolution before it is saved.
5. **Check the model's work.** Make the resolver escalate whenever the search finds nothing,
   whatever the model says.
6. **Another language.** Call the resolver from JavaScript using only HTTP.

## Glossary

**A2A** agent-to-agent protocol. **MCP** protocol connecting agents to tools.
**JSON-RPC** a way to call methods using JSON. **SSE** Server-Sent Events, one-way
streaming over HTTP. **LLM** large language model.

## Read more

- Specification: <https://a2a-protocol.org/latest/specification/>
- Python SDK: <https://github.com/a2aproject/a2a-python>
- MCP: <https://modelcontextprotocol.io>
