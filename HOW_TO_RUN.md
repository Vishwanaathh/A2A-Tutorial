# How to run this project

Run every command from the project folder (the folder containing this file).

## What you need

1. [Python](https://www.python.org) 3.10 or newer
2. [Ollama](https://ollama.com)

## First time only

Download the model (about 1 GB):

```bash
ollama pull qwen2.5:1.5b
```

Create a virtual environment and install the packages.

Windows:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

macOS / Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Run the web app

Make sure Ollama is running, then:

Windows:

```powershell
.venv\Scripts\python -m app.ui.web
```

macOS / Linux:

```bash
.venv/bin/python -m app.ui.web
```

Open <http://127.0.0.1:8000>, type a problem and press **Send request**. Try:

| Problem | What happens |
|---------|--------------|
| `my wifi keeps disconnecting during meetings` | Resolved from the knowledge base |
| `I forgot my password` | Resolved from the knowledge base |
| `the coffee machine is broken` | No help article, so it is escalated |

The web app starts both agents for you. **Reset document** removes all tickets.
Press `Ctrl+C` in the terminal to stop.

## Run in the terminal instead

Stop the web app first, because both use the same ports.

```powershell
.venv\Scripts\python -m app.ui.cli "printer will not print"
```

On macOS / Linux use `.venv/bin/python`, here and below.

## Run the lesson examples

Lessons 3 and 4 need two terminals:

```powershell
.venv\Scripts\python examples\01_echo_agent.py     # terminal 1
.venv\Scripts\python examples\02_client.py         # terminal 2
.venv\Scripts\python examples\03_raw_http.py       # terminal 2
```

Lesson 5 also needs two:

```powershell
.venv\Scripts\python examples\04_task_agent.py         # terminal 1
.venv\Scripts\python examples\05_streaming_client.py   # terminal 2
```

Lesson 7 needs one:

```powershell
.venv\Scripts\python examples\06_mcp_client.py
```

On macOS / Linux write the paths with `/`.

## If something goes wrong

| What you see | What to do |
|--------------|------------|
| Cannot reach Ollama | Start the Ollama app, or run `ollama serve`. |
| Model is not downloaded | Run `ollama pull qwen2.5:1.5b`. |
| Is port ... already in use? | Close the other run, or change the ports (below). |
| `No module named a2a` | Use the `.venv` Python shown above, not plain `python`. |
| `No module named app` | Change to the project folder. |
| The first answer is slow | The model is still loading. |

## Change the model or ports

Copy `.env.example` to `.env` and edit it.

## Rebuild the PDF lessons (optional)

Needs Chrome, Edge or Chromium.

```powershell
.venv\Scripts\python -m pip install -r requirements-docs.txt
.venv\Scripts\python tools\build_pdfs.py
```
