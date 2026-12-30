"""Lesson 3: the smallest useful A2A agent. It repeats whatever you send it.

Run:  python examples/01_echo_agent.py
Then open http://127.0.0.1:9101/.well-known/agent-card.json
"""

import uvicorn
from a2a.helpers import new_text_message
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill
from starlette.applications import Starlette

PORT = 9101

# 1. The Agent Card: how other agents find out who you are and how to call you.
card = AgentCard(
    name="Echo",
    description="Repeats what you say.",
    version="1.0.0",
    supported_interfaces=[
        AgentInterface(url=f"http://127.0.0.1:{PORT}/", protocol_binding="JSONRPC", protocol_version="1.0")
    ],
    capabilities=AgentCapabilities(streaming=False),
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    skills=[AgentSkill(id="echo", name="Echo", description="Echoes text back", tags=["demo"])],
)


# 2. The Agent Executor: your agent's logic.
class EchoExecutor(AgentExecutor):
    async def execute(self, context: RequestContext, event_queue: EventQueue):
        reply = f"You said: {context.get_user_input()}"
        await event_queue.enqueue_event(new_text_message(reply, context_id=context.context_id))

    async def cancel(self, context: RequestContext, event_queue: EventQueue):
        raise NotImplementedError("Nothing to cancel: replies are immediate")


# 3. The server: publishes the card and accepts JSON-RPC calls.
handler = DefaultRequestHandler(
    agent_executor=EchoExecutor(), task_store=InMemoryTaskStore(), agent_card=card
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])

if __name__ == "__main__":
    print(f"Echo agent on http://127.0.0.1:{PORT}  (Ctrl+C to stop)")
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")
