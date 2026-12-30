# What each file does

## Agents (`app/agents/`)

| File | What it does |
|------|--------------|
| `request_agent.py` | **Agent 1.** Rewrites your problem, opens a ticket, asks the resolver over A2A. Port 9001. |
| `resolver_agent.py` | **Agent 2.** Reads the ticket, searches the knowledge base, writes a resolution. Port 9002. |

## A2A (`app/a2a_protocol/`)

| File | What it does |
|------|--------------|
| `server.py` | **The A2A server.** Builds an Agent Card and serves an agent over JSON-RPC. Used by both agents. |
| `client.py` | Sends one A2A message, checks the Task succeeded, and records the raw JSON. |
| `task_agent.py` | The Task lifecycle both agents share: submitted, working, completed or failed. |

## MCP (`app/mcp_tools/`)

| File | What it does |
|------|--------------|
| `client.py` | Starts an agent's MCP server and calls its tools. |
| `request_server.py` | Tools for agent 1: `read_document`, `create_ticket`. |
| `resolver_server.py` | Tools for agent 2: `read_ticket`, `search_knowledge_base`, `add_resolution`. |
| `document_store.py` | The code that actually reads and edits the document. |

## Shared helpers (`app/shared/`)

| File | What it does |
|------|--------------|
| `config.py` | Model name, ports and agent descriptions. |
| `llm.py` | Asks the local model a question through Ollama. |
| `events.py` | Lets an agent report progress to the screen. Not part of A2A. |

## Interface (`app/ui/`)

| File | What it does |
|------|--------------|
| `web.py` | The web server. Sends your problem to agent 1 and feeds the browser. Port 8000. |
| `cli.py` | The same thing in the terminal. |
| `launcher.py` | Checks Ollama, starts both agents and collects their events. |
| `static/index.html` | Layout of the web page. |
| `static/app.js` | Browser logic: sends requests, shows steps, the document and the raw messages. |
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
