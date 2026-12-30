"""Reads and edits the help desk document. Plain Python: no MCP or A2A here."""

import os
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"
TEMPLATE = DATA / "helpdesk.template.md"
DOCUMENT = Path(os.getenv("HELPDESK_DOC") or DATA / "helpdesk.md")


def read() -> str:
    if not DOCUMENT.exists():
        reset()
    return DOCUMENT.read_text(encoding="utf-8")


def _write(text: str):
    temporary = DOCUMENT.with_suffix(".tmp")
    temporary.write_text(text, encoding="utf-8")
    os.replace(temporary, DOCUMENT)  # readers never see a half-written file


def reset():
    """Start again from the clean template."""
    _write(TEMPLATE.read_text(encoding="utf-8"))


def _one_line(text: str) -> str:
    # Stops text from a user or a model adding headings and breaking the layout.
    return " ".join(text.split())


def create_ticket(title: str, request: str) -> str:
    text = read()
    ticket_id = f"TICKET-{len(re.findall(r'^### TICKET-', text, re.M)) + 1:03d}"
    _write(
        f"{text.rstrip()}\n\n### {ticket_id}: {_one_line(title)}\n"
        f"- Status: Open\n- Request: {_one_line(request)}\n- Resolution: (pending)\n"
    )
    return ticket_id


def _find_ticket(text: str, ticket_id: str) -> re.Match:
    match = re.search(rf"^### {re.escape(ticket_id)}:.*?(?=^### |\Z)", text, re.M | re.S)
    if not match:
        raise ValueError(f"No ticket called {ticket_id}")
    return match


def read_ticket(ticket_id: str) -> str:
    return _find_ticket(read(), ticket_id).group().strip()


def add_resolution(ticket_id: str, resolution: str, status: str = "Resolved") -> str:
    text = read()
    match = _find_ticket(text, ticket_id)
    ticket = match.group()
    if "- Resolution: (pending)" not in ticket:
        raise ValueError(f"{ticket_id} is already resolved")
    ticket = ticket.replace("- Status: Open", f"- Status: {_one_line(status)}", 1)
    ticket = ticket.replace("- Resolution: (pending)", f"- Resolution: {_one_line(resolution)}", 1)
    _write(text[: match.start()] + ticket + text[match.end():])
    return f"{ticket_id} marked as {status}"


def search_knowledge_base(query: str) -> str:
    """Return the article sharing the most words with the query, or "" if none do."""
    words = set(re.findall(r"[a-z]+", query.lower().replace("wi-fi", "wifi")))
    knowledge = read().split("## Tickets")[0]
    best, best_score = "", 0
    for article in re.split(r"^### ", knowledge, flags=re.M)[1:]:
        keywords = re.search(r"^Keywords:(.*)$", article, re.M)
        score = len(words & set(re.findall(r"[a-z]+", keywords.group(1)))) if keywords else 0
        if score > best_score:
            best, best_score = article.strip(), score
    return best
