"""Lets an agent use the tools of its own MCP server."""

import contextlib
import os
import sys

from mcp import Client, StdioServerParameters

from app.shared.config import ROOT
from app.shared.events import emit


@contextlib.asynccontextmanager
async def mcp_tools(server: str, agent: str, context_id: str):
    """Start the MCP server, and yield a function that calls its tools."""
    parameters = StdioServerParameters(
        command=sys.executable, args=["-m", f"app.mcp_tools.{server}"], env=dict(os.environ), cwd=ROOT
    )
    async with Client(parameters) as client:

        async def call(tool: str, **arguments) -> str:
            result = await client.call_tool(tool, arguments)
            text = "\n".join(block.text for block in result.content if block.type == "text")
            if result.is_error:
                raise RuntimeError(f"MCP tool {tool} failed: {text}")
            emit("mcp", context_id, agent=agent, tool=tool, arguments=arguments, result=text)
            return text

        yield call
