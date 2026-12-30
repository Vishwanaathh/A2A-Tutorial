"""Agent 2, the resolver agent.

Receives a ticket ID over A2A. The model reads the ticket, searches the knowledge
base and records a resolution using the MCP tools.
"""

from a2a.helpers import get_data_parts
from a2a.server.agent_execution import RequestContext
from a2a.types import AgentSkill

from app.a2a_protocol.server import make_card, serve
from app.agents.resolver_agent.mcp_client import use_tools
from app.agents.resolver_agent.task_lifecycle import ResolverTaskLifecycle
from app.shared.config import RESOLVER
from app.shared.events import emit

PROMPT = (
    "You resolve help desk tickets using your tools. First call read_ticket. Then call "
    "search_knowledge_base with the problem. Then call add_resolution with a short fix taken "
    "only from the article and status Resolved. If the search finds nothing, use status Escalated."
)


class ResolverAgent(ResolverTaskLifecycle):
    async def work(self, context: RequestContext) -> str:
        ticket_id = get_data_parts(context.message.parts)[0]["ticket_id"]
        emit("status", context.context_id, agent=RESOLVER["name"], text=f"Working on {ticket_id}")
        arguments, _ = await use_tools(PROMPT, f"Please resolve {ticket_id}.", context.context_id, final_tool="add_resolution")
        return arguments["resolution"]


if __name__ == "__main__":
    card = make_card(
        RESOLVER["name"], RESOLVER["description"], RESOLVER["port"],
        AgentSkill(id="resolve-ticket", name="Resolve a ticket", description="Gives a simple fix from the knowledge base", tags=["helpdesk"]),
    )
    serve(card, ResolverAgent(), RESOLVER["port"])
