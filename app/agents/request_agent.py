"""Agent 1, the request agent.

Takes a problem in the user's own words, opens a ticket through its MCP server,
and asks the resolver agent (over A2A) to resolve it.
"""

from a2a.server.agent_execution import RequestContext
from a2a.types import AgentSkill

from app.a2a_protocol.client import artifact_text, send
from app.a2a_protocol.server import make_card, serve
from app.shared.config import REQUESTER, RESOLVER, agent_url
from app.shared.events import emit
from app.shared.llm import ask
from app.mcp_tools.client import mcp_tools
from app.a2a_protocol.task_agent import TaskAgent

PROMPT = (
    "Rewrite the user's computer problem as one clear support request sentence. "
    "Keep every detail and add none. Do not try to solve it. Reply with the sentence only."
)


class RequestAgent(TaskAgent):
    name = REQUESTER["name"]
    artifact_name = "ticket-outcome"

    async def work(self, context: RequestContext) -> str:
        problem = context.get_user_input()
        context_id = context.context_id

        emit("status", context_id, agent=self.name, text="Writing up your request")
        request = await ask(PROMPT, problem)

        async with mcp_tools("request_server", self.name, context_id) as call:
            title = request[:60].rstrip() + ("..." if len(request) > 60 else "")
            ticket_id = await call("create_ticket", title=title, request=request)

        emit("status", context_id, agent=self.name, text=f"Sending {ticket_id} to the resolver")
        # The user's own words go along too, in case the rewrite lost something.
        task = await send(
            self.name, agent_url(RESOLVER), f"Please resolve {ticket_id}.", context_id,
            data={"ticket_id": ticket_id, "original_problem": problem},
        )
        return f"{ticket_id}: {artifact_text(task)}"


if __name__ == "__main__":
    card = make_card(
        REQUESTER["name"], REQUESTER["description"], REQUESTER["port"],
        AgentSkill(id="open-ticket", name="Open a ticket", description="Turns a problem into a tracked request", tags=["helpdesk"]),
    )
    serve(card, RequestAgent(), REQUESTER["port"])
