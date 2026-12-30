"""Lesson 7: talk to one of the MCP servers yourself. No model and no A2A.

Run:  python examples/06_mcp_client.py
"""

import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

ROOT = Path(__file__).resolve().parents[1]


async def main():
    async with Client(StdioServerParameters(command=sys.executable, args=["-m", "app.mcp_tools.resolver_server"], cwd=ROOT)) as client:
        for tool in (await client.list_tools()).tools:
            print(f"{tool.name}: {tool.description}")
        result = await client.call_tool("search_knowledge_base", {"query": "my printer will not print"})
        print("\n" + result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())
