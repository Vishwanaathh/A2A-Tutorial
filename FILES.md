# What each file does

## Request agent (`app/agents/request_agent/`)

| File | What it does |
|------|--------------|
| `agent.py` | **Agent 1.** Has the model open a ticket, then asks the resolver. Port 9001. |
| `mcp_client.py` | Its tool loop: shows the model its MCP tools and runs the ones it picks. |
| `task_lifecycle.py` | Its Task states: submitted, working, completed or failed. |
| `a2a_client.py` | Calls the resolver agent over A2A. |

## Resolver agent (`app/agents/resolver_agent/`)

| File | What it does |
|------|--------------|
| `agent.py` | **Agent 2.** Has the model read the ticket, search and record a fix. Port 9002. |
| `mcp_client.py` | Its own tool loop. |
| `task_lifecycle.py` | Its own Task states. |

## A2A server (`app/a2a_protocol/`)

| File | What it does |
|------|--------------|
| `server.py` | Builds an Agent Card and serves an agent over JSON-RPC. |

## MCP servers (`app/mcp_tools/`)

| File | What it does |
|------|--------------|
| `request_server.py` | Tools for agent 1: `read_document`, `create_ticket`. |
| `resolver_server.py` | Tools for agent 2: `read_ticket`, `search_knowledge_base`, `add_resolution`. |
| `document_store.py` | The code that actually reads and edits the document. |

## Shared helpers (`app/shared/`)

| File | What it does |
|------|--------------|
| `config.py` | Model name, ports and agent descriptions. |
| `llm.py` | Sends messages and tools to the local model through Ollama. |
| `events.py` | Lets an agent report progress to the screen. Not part of A2A. |

## Interface (`app/ui/`)

| File | What it does |
|------|--------------|
| `a2a_client.py` | Sends your problem to agent 1 over A2A. |
| `web.py` | The web server. Sends your problem to agent 1 and feeds the browser. Port 8000. |
| `cli.py` | The same thing in the terminal. |
| `launcher.py` | Checks Ollama, starts both agents and collects their events. |
| `static/index.html` | The web page and its SVG robots and icons. |
| `static/app.js` | Browser logic: animates the agents and tools, shows the document and raw messages. |
| `static/style.css` | Appearance, including dark mode. |

Each folder also has a short `__init__.py`, which makes it a Python package.

## Lesson examples (`examples/`)

| File | What it does |
|------|--------------|
| `01_echo_agent.py` | The smallest A2A server. |
| `02_client.py` | Calls it with the SDK. |
| `03_raw_http.py` | Calls it with plain HTTP, to show the protocol. |
| `04_task_agent.py` | An agent that uses Tasks and streaming. |
| `05_streaming_client.py` | Watches a Task change state. |
| `06_mcp_client.py` | Lists and calls MCP tools directly. |

## Everything else

| File | What it does |
|------|--------------|
| `data/helpdesk.template.md` | The clean document: fictional knowledge base, no tickets. |
| `data/helpdesk.md` | The working copy the agents edit. Created on first run, ignored by git. |
| `README.md` | Start here. |
| `HOW_TO_RUN.md` | Steps to install and run, with troubleshooting. |
| `docs/*.md` | The lessons. |
| `docs/pdf/` | The lessons as PDFs. |
| `docs/images/` | Screenshot used by the README. |
| `tools/build_pdfs.py` | Rebuilds the PDFs from the Markdown. |
| `requirements.txt` | Packages needed to run. |
| `requirements-docs.txt` | Extra package needed to rebuild the PDFs. |
| `.env.example` | Settings you can copy to `.env`. |
| `.gitignore` | Keeps local settings, the virtual environment and working data out of git. |
