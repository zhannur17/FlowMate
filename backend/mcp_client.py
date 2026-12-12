
import asyncio
import os
import sys

from pathlib import Path
from mcp import Client, StdioServerParameters


BASE_DIR = Path(__file__).resolve().parent.parent


def create_mcp_client():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "backend.mcp_server"],
        cwd=str(BASE_DIR),
        env=dict(os.environ)
    )

    return Client(server_params)


async def test_mcp_connection():

    print("Connecting to FlowMate MCP Server...")

    async with create_mcp_client() as client:

        print("MCP connection established!")

        response = await client.list_tools()

        tools = getattr(response, "tools", response)

        print("\nAvailable MCP tools:")

        for index, tool in enumerate(tools, 1):
            print(f"{index}. {tool.name}")

        print(f"\nTotal tools: {len(tools)}")

        print("\nTesting employee profile:")

        profile = await client.call_tool(
            "get_employee_profile",
            {"employee_id": 1}
        )

        print(profile)

        print("\nTesting onboarding progress:")

        progress = await client.call_tool(
            "get_onboarding_progress",
            {"employee_id": 1}
        )

        print(progress)

    print("\nMCP connection test completed!")


if __name__ == "__main__":
    asyncio.run(test_mcp_connection())
