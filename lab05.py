# ┌───────────────────────────────────────┐
# │              MCP Host                 │
# │                                       │
# │    LLM ◄──────► Agentic Loop          │
# │                       │               │
# │                 MCP Client            │
# └───────────────────────┬───────────────┘
#                         │
#                    MCP Protocol
#                         │
# ┌───────────────────────▼───────────────┐
# │              MCP Server               │
# │                                       │
# │    get_stock_price()                  │
# │    calculate_portfolio_value()        │
# └───────────────────────────────────────┘

# Client Lifecycle 

# 1. Establish transport
#          │
#          ▼
# 2. Initialize session
#          │
#          ▼
# 3. Discover capabilities/tools
#          │
#          ▼
# 4. Execute tools
#          │
#          ▼
# 5. Process responses
#          │
#          ▼
# 6. Close session and transport

# Resource Lifecycle - 
# ┌────────────────────────────────────────────┐
# │ stdio_client context                       │
# │                                            │
# │  Transport opened                          │
# │                                            │
# │  ┌──────────────────────────────────────┐  │
# │  │ ClientSession context                │  │
# │  │                                      │  │
# │  │ Session created                      │  │
# │  │                                      │  │
# │  │ session.initialize()                 │  │
# │  │ session.list_tools()                 │  │
# │  │ session.call_tool()                  │  │
# │  │                                      │  │
# │  │ Session closed                       │  │
# │  └──────────────────────────────────────┘  │
# │                                            │
# │  Transport closed                          │
# │  Subprocess cleaned up                     │
# └────────────────────────────────────────────┘

import asyncio
import sys

from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    # Configure the MCP server
    server_path = Path(__file__).resolve().with_name("lab04.py")

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_path)]
    )

    # Establish the transport
    async with stdio_client(server_params) as (read, write):

        print("Transport Established")

        # Create and initialize the session
        async with ClientSession(read, write) as session:

            init_result = await session.initialize()

            print("Session Initialized")
            print(init_result.model_dump_json(indent=2))

            # Discover available tools
            tool_result = await session.list_tools()

            for tool in tool_result.tools:
                print("\nTool Name:", tool.name)
                print("Description:", tool.description)
                print("Input Schema:", tool.inputSchema)
                print("Output Schema:", tool.outputSchema)

            # Execute a tool
            result = await session.call_tool(
                "get_stock_price",
                arguments={"symbol": "AAPL"}
            )

            print(result.model_dump_json(indent=2))

        print("Session Closed")

    print("Transport Closed")


if __name__ == "__main__":
    asyncio.run(main())