import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "lab04.py"]
    )

    print("Starting MCP server...", flush=True)

    async with stdio_client(server_params) as (read, write):

        print("Transport established", flush=True)

        async with ClientSession(read, write) as session:

            print("Initializing session...", flush=True)

            await asyncio.wait_for(
                session.initialize(),
                timeout=15
            )

            print("Session initialized", flush=True)

            print("\nDiscovering tools...", flush=True)

            tools = await asyncio.wait_for(
                session.list_tools(),
                timeout=15
            )

            for tool in tools.tools:
                print("Discovered:", tool.name)

            print("\nCalling get_stock_price...", flush=True)

            result = await asyncio.wait_for(
                session.call_tool(
                    "get_stock_price",
                    arguments={"symbol": "AAPL"}
                ),
                timeout=15
            )

            print("\nTool result:")
            print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())