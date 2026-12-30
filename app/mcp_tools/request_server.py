"""MCP server for the request agent: it may read the document and open tickets."""

from mcp.server.mcpserver import MCPServer

from app.mcp_tools import document_store

server = MCPServer("helpdesk-requests", log_level="WARNING")


@server.tool()
def read_document() -> str:
    """Read the whole help desk document."""
    return document_store.read()


@server.tool()
def create_ticket(title: str, request: str) -> str:
    """Add a new open ticket to the document and return its ID."""
    return document_store.create_ticket(title, request)


if __name__ == "__main__":
    server.run("stdio")
