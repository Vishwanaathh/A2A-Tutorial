# Lesson 2: Setup

## What to install

1. Python 3.10 or newer.
2. [Ollama](https://ollama.com), which runs language models on your own computer.
3. The model: `ollama pull qwen2.5:1.5b` (about 1 GB).

## Project environment

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Check it works

```bash
ollama list                     # qwen2.5:1.5b should appear
python -m app.ui.cli "my wifi keeps disconnecting"
```

## Settings

Copy `.env.example` to `.env` to change the model or ports. To try a larger model, run
`ollama pull <name>` and set `A2A_MODEL=<name>`.

## If something goes wrong

| What you see | What to do |
|--------------|------------|
| Cannot reach Ollama | Start the Ollama app, or run `ollama serve`. |
| Model is not downloaded | Run the `ollama pull` command shown. |
| Port already in use | Close the earlier run, or change the port in `.env`. |
| `No module named a2a` | Activate the virtual environment and install the requirements. |
| The first answer is slow | The model is loading. Later answers are faster. |
