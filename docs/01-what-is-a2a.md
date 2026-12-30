# Lesson 1: What is A2A?

**Agent2Agent (A2A)** is an open protocol that lets one AI agent ask another for help,
even when they were built by different people, in different languages, on different models.
Without it, every pair of agents needs its own custom glue.

An A2A agent does not reveal how it works inside. You see only what it says it can do,
and what it sends back.

## The words you need

| Term | Meaning |
|------|---------|
| Agent Card | A JSON description of an agent: name, address, skills. Published at `/.well-known/agent-card.json`. |
| Client | Whoever sends the request. An agent can be a client. |
| Server | The agent that receives it. |
| Message | One turn of communication, from `ROLE_USER` (the caller) or `ROLE_AGENT`. |
| Part | A piece of a message: `text`, `data` (JSON), `url` or `raw` (file bytes). |
| Task | A tracked piece of work with an ID and a state. |
| Artifact | The result a Task produces. |
| contextId | Groups the messages and tasks that belong to one conversation. |

## How an exchange goes

```
Client                                   Server
  | GET /.well-known/agent-card.json  ->   |   who are you?
  | <- Agent Card                          |
  | SendMessage                       ->   |   please do this
  | <- Message (quick answer)              |
  |    or Task (tracked work)              |
```

## A2A and MCP

They solve different problems and work well together.

- **MCP** (Model Context Protocol) connects an agent to **its tools and data**.
- **A2A** connects an agent to **other agents**.

In this tutorial the resolver reads a ticket with MCP, and is asked to do so with A2A.

Specification: <https://a2a-protocol.org/latest/specification/>
