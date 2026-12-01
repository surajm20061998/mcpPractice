import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

SERVER_URL = "http://127.0.0.1:8000/mcp"

async def main() : 
    async with streamable_http_client(SERVER_URL) as (
        read,
        write,
        get_session_id
    ) :
        async with ClientSession(read, write) as session:
            initialization = await session.initialize() 
            print("\nInitialization:")
            print(initialization.model_dump_json(indent=2))
            
            tools = await session.list_tools()
            
            print("\nAvailable Tools:")
            for tool in tools.tools:
                print(tool.name)
                
            result = await session.call_tool("get_stock_price", arguments={"symbol":"AAPL"})
            print("\nTool Result : ")
            print(result.model_dump_json(indent=2))

if __name__ == "__main__":
    asyncio.run(main())