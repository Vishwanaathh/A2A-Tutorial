"""Agent 2, the resolver agent.

Receives a ticket ID over A2A, looks things up through its MCP server, writes a
simple resolution into the document, and returns it as the Task's artifact.
"""

import re

from a2a.helpers import get_data_parts
from a2a.server.agent_execution import RequestContext
from a2a.types import AgentSkill

from app.a2a_protocol.server import make_card, serve
from app.shared.config import RESOLVER
from app.shared.events import emit
from app.shared.llm import ask
from app.mcp_tools.client import mcp_tools
from app.a2a_protocol.task_agent import TaskAgent

PROMPT = (
    "You are a help desk assistant. Using only the help article, tell the user what to do "
    "in at most three short sentences. Do not add steps that are not in the article."
)
ESCALATE = "No help article covers this, so please pass the ticket to a human technician."


class ResolverAgent(TaskAgent):
    name = RESOLVER["name"]
    artifact_name = "resolution"

    async def work(self, context: RequestContext) -> str:
        data = get_data_parts(context.message.parts)
        if not data or "ticket_id" not in data[0]:
            raise ValueError("Send a data part containing ticket_id")
        ticket_id = data[0]["ticket_id"]
        context_id = context.context_id

        async with mcp_tools("resolver_server", self.name, context_id) as call:
            ticket = await call("read_ticket", ticket_id=ticket_id)
            problem = re.search(r"^- Request: (.*)$", ticket, re.M).group(1)
            article = await call("search_knowledge_base", query=f"{ticket} {data[0].get('original_problem', '')}")
            if article:
                emit("status", context_id, agent=self.name, text="Writing a resolution")
                resolution = await ask(PROMPT, f"Help article:\n{article}\n\nThe user's problem:\n{problem}")
            else:
                resolution = ESCALATE
            status = "Resolved" if article else "Escalated"
            await call("add_resolution", ticket_id=ticket_id, resolution=resolution, status=status)
        return resolution


if __name__ == "__main__":
    card = make_card(
        RESOLVER["name"], RESOLVER["description"], RESOLVER["port"],
        AgentSkill(id="resolve-ticket", name="Resolve a ticket", description="Gives a simple fix from the knowledge base", tags=["helpdesk"]),
    )
    serve(card, ResolverAgent(), RESOLVER["port"])
