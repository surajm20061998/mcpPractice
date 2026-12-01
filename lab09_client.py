import asyncio
import sys

from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER_PATH = Path(__file__).resolve().with_name("lab09_server.py")

ROLE_PERMISSIONS = {
    "viewer" : {
        "list_documents",
        "read_document"
    },
    "admin" : {
        "list_documents",
        "read_document",
        "delete_document"
    }
}

SENSITIVE_TOOLS = {
    "delete_document"
}


async def secure_execute_tool(session, role, tool_name, arguments):
    allowed_tools = ROLE_PERMISSIONS.get(role, set())
    
    if tool_name not in allowed_tools:
        return {
            "isError" : True,
            "error" : "Permission Denied"
        }
        
    if tool_name in SENSITIVE_TOOLS:
        approval = input(f"Approve {tool_name} with" f"{arguments} ? [yes/no]")
        if approval.strip().lower() != "yes":
            return {
                "isError" : True,
                "error" : "User Denied Execution"
            }
    
    try : 
        result = await asyncio.wait_for(
            session.call_tool(
                tool_name,
                arguments=arguments
            ),
            timeout=5
        )
        return result.model_dump(
            mode="json",
            exclude_none=True
        )
    except Exception as e:
        return {
            "isError" : True,
            "error" : str(e)
        }
        
async def main() :
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)]
    )
    
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            result = await secure_execute_tool(
                session,
                role = "viewer",
                tool_name="read_document",
                arguments={"document_id" : "doc1"}
            )
            print("\nViewer reading document:")
            print(result)
            
            result = await secure_execute_tool(
                session,
                role="viewer",
                tool_name="delete_document",
                arguments={"document_id" : "doc1"}
            )
            print("\nViewer deleting document:")
            print(result)
            
            result = await secure_execute_tool(
                session,
                role="admin",
                tool_name="delete_document",
                arguments={"document_id" : "doc1"}
            )
            print("\nAdmin deleting document:")
            print(result)
            
if __name__ == "__main__":
    asyncio.run(main())