"""The resolver agent's MCP client. It shows the model the tools on its MCP server and
runs whichever ones the model asks for."""

import os
import sys

from mcp import Client, StdioServerParameters

from app.shared.config import ROOT
from app.shared.events import emit
from app.shared.llm import chat

SERVER = "app.mcp_tools.resolver_server"
MAX_STEPS = 6  # so a confused model cannot loop forever


async def use_tools(system: str, prompt: str, context_id: str, final_tool: str) -> tuple[dict, str]:
    """Let the model call tools until final_tool succeeds.

    Returns the arguments the model gave final_tool, and what the tool replied.
    """
    parameters = StdioServerParameters(command=sys.executable, args=["-m", SERVER], env=dict(os.environ), cwd=ROOT)
    async with Client(parameters) as client:
        # 1. Describe the server's tools to the model.
        tools = [
            {"type": "function", "function": {"name": t.name, "description": t.description, "parameters": t.input_schema}}
            for t in (await client.list_tools()).tools
        ]
        messages = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
        for _ in range(MAX_STEPS):
            # 2. The model replies with the tool calls it wants.
            reply = await chat(messages, tools)
            messages.append(reply)
            if not reply.get("tool_calls"):
                messages.append({"role": "user", "content": f"Use your tools. You still need to call {final_tool}."})
                continue
            # 3. We run them and hand the results back.
            for wanted in reply["tool_calls"]:
                tool, arguments = wanted["function"]["name"], wanted["function"]["arguments"]
                result = await client.call_tool(tool, arguments)
                text = "\n".join(block.text for block in result.content if block.type == "text")
                emit("mcp", context_id, agent="Resolver agent", tool=tool, arguments=arguments, result=text)
                messages.append({"role": "tool", "tool_name": tool, "content": text or "(nothing found)"})
                if tool == final_tool and not result.is_error:
                    return arguments, text
    raise RuntimeError(f"The model did not manage to call {final_tool}")
