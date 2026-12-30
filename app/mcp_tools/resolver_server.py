"""MCP server for the resolver agent: it may search, read tickets and resolve them."""

from mcp.server.mcpserver import MCPServer

from app.mcp_tools import document_store

server = MCPServer("helpdesk-resolutions", log_level="WARNING")


@server.tool()
def read_ticket(ticket_id: str) -> str:
    """Read one ticket from the document."""
    return document_store.read_ticket(ticket_id)


@server.tool()
def search_knowledge_base(query: str) -> str:
    """Find the help article that best matches the query. Empty if none does."""
    return document_store.search_knowledge_base(query)


@server.tool()
def add_resolution(ticket_id: str, resolution: str, status: str = "Resolved") -> str:
    """Write the resolution into a ticket and set its status: Resolved or Escalated."""
    return document_store.add_resolution(ticket_id, resolution, status)


if __name__ == "__main__":
    server.run("stdio")
