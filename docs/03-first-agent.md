# Lesson 3: Your first agent

No language model yet. An agent that repeats what you say has every part a real one has.

## Run it

```bash
python examples/01_echo_agent.py     # terminal 1
python examples/02_client.py         # terminal 2
```

You should see `You said: Hello, agent!`. Also open
<http://127.0.0.1:9101/.well-known/agent-card.json> in a browser.

## The three parts of a server

**1. The Agent Card** says who you are and where to call you.

```python
card = AgentCard(
    name="Echo",
    supported_interfaces=[AgentInterface(
        url="http://127.0.0.1:9101/", protocol_binding="JSONRPC", protocol_version="1.0")],
    skills=[AgentSkill(id="echo", name="Echo", ...)],
    ...
)
```

**2. The Agent Executor** is your logic. Read the input, put the answer on the event queue.

```python
class EchoExecutor(AgentExecutor):
    async def execute(self, context, event_queue):
        reply = f"You said: {context.get_user_input()}"
        await event_queue.enqueue_event(new_text_message(reply, context_id=context.context_id))
```

**3. The web app** joins them. The SDK supplies the routes.

```python
handler = DefaultRequestHandler(agent_executor=EchoExecutor(),
                                task_store=InMemoryTaskStore(), agent_card=card)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

## The client

`create_client` fetches the card, chooses a transport and returns an object you can
send messages with. You only need the agent's base address.

## Try this

Make the agent reply in capital letters. Then update its card to say so.
