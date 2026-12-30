# A2A Tutorial: two local agents, one help desk

Learn the **Agent2Agent (A2A) protocol** by running two agents on your own computer.
No cloud account and no API key: the model runs locally with [Ollama](https://ollama.com).

- The **request agent** turns your problem into a ticket.
- The **resolver agent** gives it a simple resolution.
- They talk to each other using **A2A**.
- Each reads and edits a shared document through its own **MCP** server.

![The web app after one request](docs/images/web-app.png)

```
 You ──A2A──> Request agent ──A2A──> Resolver agent
                  │                        │
                 MCP                      MCP
                  │                        │
                  └───>  helpdesk.md  <────┘
```

## Quick start

Full steps and troubleshooting: [HOW_TO_RUN.md](HOW_TO_RUN.md)

You need Python 3.10 or newer and Ollama.

```bash
ollama pull qwen2.5:1.5b

git clone https://github.com/Vishwanaathh/A2A-Tutorial.git
cd A2A-Tutorial
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python -m app.ui.web             # then open http://127.0.0.1:8000
```

Prefer the terminal? `python -m app.ui.cli "my printer will not print"`

## Lessons

| # | Lesson | Code you run | PDF |
|---|--------|--------------|-----|
| 1 | [What is A2A?](docs/01-what-is-a2a.md) | | [PDF](docs/pdf/01-what-is-a2a.pdf) |
| 2 | [Setup](docs/02-setup.md) | | [PDF](docs/pdf/02-setup.pdf) |
| 3 | [Your first agent](docs/03-first-agent.md) | `examples/01`, `02` | [PDF](docs/pdf/03-first-agent.pdf) |
| 4 | [On the wire](docs/04-on-the-wire.md) | `examples/03` | [PDF](docs/pdf/04-on-the-wire.pdf) |
| 5 | [Tasks and streaming](docs/05-tasks-and-streaming.md) | `examples/04`, `05` | [PDF](docs/pdf/05-tasks-and-streaming.pdf) |
| 6 | [Two agents working together](docs/06-two-agents.md) | `app/` | [PDF](docs/pdf/06-two-agents.pdf) |
| 7 | [Giving agents tools with MCP](docs/07-mcp-tools.md) | `examples/06` | [PDF](docs/pdf/07-mcp-tools.pdf) |
| 8 | [Going further](docs/08-going-further.md) | exercises | [PDF](docs/pdf/08-going-further.pdf) |

All lessons in one file: [a2a-tutorial-handbook.pdf](docs/pdf/a2a-tutorial-handbook.pdf)

## Layout

```
app/
  agents/         the request agent and the resolver agent
  a2a_protocol/   A2A server, client and Task lifecycle
  mcp_tools/      MCP servers, MCP client and the document code
  shared/         settings, model calls, progress events
  ui/             web page, terminal app, agent launcher
data/             the shared document
docs/             lessons and PDFs
examples/         small standalone programs for each lesson
```

Run commands from the repository root. What every file does: [FILES.md](FILES.md)

## Scope

This is teaching code. It listens only on `127.0.0.1` and has no authentication.
Do not expose it to a network. See [Going further](docs/08-going-further.md).
The help desk, its company and its tickets are fictional.

Written against A2A protocol 1.0, `a2a-sdk` 1.4.1 and `mcp` 2.4.1.
