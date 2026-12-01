# Low level implementatin of an MCP server without using FastMCP

import asyncio

import mcp.types as types

from mcp.server import Server
from mcp.server.stdio import stdio_server


server = Server("low-level-math-server")


@server.list_tools()
async def list_tools():

    return [
        types.Tool(
            name="add",
            description="Add two integers",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {"type": "integer"},
                    "b": {"type": "integer"}
                },
                "required": ["a", "b"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name, arguments):

    if name == "add":

        result = arguments["a"] + arguments["b"]

        return [
            types.TextContent(
                type="text",
                text=str(result)
            )
        ]

    raise ValueError(f"Unknown tool: {name}")


async def main():

    async with stdio_server() as (read, write):

        await server.run(
            read,
            write,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())