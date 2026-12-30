"""Agent 1, the request agent.

The model opens a ticket using the MCP tools. The agent then asks the resolver
agent (over A2A) to resolve it.
"""

from a2a.server.agent_execution import RequestContext
from a2a.types import AgentSkill

from app.a2a_protocol.server import make_card, serve
from app.agents.request_agent.a2a_client import ask_resolver
from app.agents.request_agent.mcp_client import use_tools
from app.agents.request_agent.task_lifecycle import RequestTaskLifecycle
from app.shared.config import REQUESTER, RESOLVER, agent_url
from app.shared.events import emit

PROMPT = (
    "You open help desk tickets. Call create_ticket once with a short title and the user's "
    "problem. Both must be plain text strings. Then reply with the ticket ID."
)


class RequestAgent(RequestTaskLifecycle):
    async def work(self, context: RequestContext) -> str:
        context_id = context.context_id

        emit("status", context_id, agent=REQUESTER["name"], text="Opening a ticket")
        _, ticket_id = await use_tools(PROMPT, context.get_user_input(), context_id, final_tool="create_ticket")

        emit("status", context_id, agent=REQUESTER["name"], text=f"Sending {ticket_id} to the resolver")
        emit("handoff", context_id, ticket=ticket_id)  # for the animation on the web page
        resolution = await ask_resolver(agent_url(RESOLVER), ticket_id, context_id)
        return f"{ticket_id}: {resolution}"


if __name__ == "__main__":
    card = make_card(
        REQUESTER["name"], REQUESTER["description"], REQUESTER["port"],
        AgentSkill(id="open-ticket", name="Open a ticket", description="Turns a problem into a tracked request", tags=["helpdesk"]),
    )
    serve(card, RequestAgent(), REQUESTER["port"])
