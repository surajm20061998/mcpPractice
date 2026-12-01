# Multiple MCP server architecture

            #            User
            #              │
            #              ▼
            #             LLM
            #              │
            #              ▼
            #       Agentic Loop
            #              │
            #              ▼
            #         Tool Router
            #      ┌───────┼───────┐
            #      │       │       │
            #      ▼       ▼       ▼
            #   Session Session Session
            #      │       │       │
            #    stdio   stdio   stdio
            #      │       │       │
            #      ▼       ▼       ▼
            #   Finance   Math    Text
            #    Server  Server  Server
            #      │       │       │
            #      ▼       ▼       ▼
            #    Tools   Tools   Tools
            
import asyncio
import sys
import json
import os

from pathlib import Path
from contextlib import AsyncExitStack
from dotenv import load_dotenv
from openai import AsyncOpenAI

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
client = AsyncOpenAI()
MODEL = os.environ["OPENAI_MODEL"]
MAX_ITERATIONS = 10

BASE_DIR = Path(__file__).resolve().parent

SERVER_CONFIG = {
    "finance" : BASE_DIR / "servers" / "finance_server.py",
    "math" : BASE_DIR / "servers" / "math_server.py",
    "text" : BASE_DIR / "servers" / "text_server.py"
}

async def main() : 
    sessions = {}
    
    async with AsyncExitStack() as stack : 
        for server_name, server_path in SERVER_CONFIG.items():
            try :
                async with AsyncExitStack() as server_stack:
                    print(f"\nConnecting to {server_name} server...")
                    
                    server_params = StdioServerParameters(
                        command = sys.executable,
                        args = [str(server_path)]
                    )
                    
                    read, write = await server_stack.enter_async_context(
                        stdio_client(server_params)
                    )
                    
                    session = await server_stack.enter_async_context(
                        ClientSession(read, write)
                    )
                    
                    await asyncio.wait_for(
                        session.initialize(),
                        timeout = 10
                    )
                    
                    stack.push_async_callback(server_stack.pop_all().aclose)
                    sessions[server_name] = session
                    print(f"Connected to {server_name}")
            except Exception as e:
                print(f"Failed to connect to {server_name}: {e}")
        if not sessions:
            print("NO MCP SERVERS AVAILABLE")
            return 
                    
        print(
            f"\nConnected to {len(sessions)}/"
            f"{len(SERVER_CONFIG)} servers"
        )
        
        llm_tools, tool_registry = await discover_tools(sessions)
        if not llm_tools:
            print("No MCP tools available.")
            return
        print("\nAvailable LLM Tools:")
        for tool in llm_tools:
            print(tool["function"]["name"])
        user_query = input("\nEnter Your Query:\n")
        answer = await run_agent(sessions, tool_registry, llm_tools, user_query)
        print("\nFinal Answer\n")
        print(answer)
        
    print("\nAll sessions and transports closed")
    
    
async def discover_tools(sessions):
    llm_tools = []
    tool_registry = {}
    
    for server_name, session in sessions.items():
        try:
            tools_result = await asyncio.wait_for(
                session.list_tools(),
                timeout=5
            )

        except Exception as e:
            print(f"Tool discovery failed for {server_name}: {e}")
            continue
        for tool in tools_result.tools:
            namespaced_name = f"{server_name}__{tool.name}"
            if namespaced_name in tool_registry:
                raise ValueError(f"Duplicate tool name : {namespaced_name}")
            
            tool_registry[namespaced_name] = {
                "server" : server_name,
                "tool_name" : tool.name
            }
            
            llm_tools.append({
                "type" : "function",
                "function" : {
                    "name" : namespaced_name,
                    "description" : (
                        f"[{server_name} server] "
                        f"{tool.description or ' '}"
                    ),
                    "parameters" : tool.inputSchema
                }
            })
    return llm_tools, tool_registry

async def route_tool(sessions, tool_registry, tool_name, arguments):
    if tool_name not in tool_registry:
        return {
            "isError" : True,
            "error" : f"Unknown tool : {tool_name}"
        }
    
    route = tool_registry[tool_name]
    server_name = route["server"]
    original_tool_name = route["tool_name"]
    
    session = sessions[server_name]
    
    print(f"\nRouting tool: {tool_name}")
    print(f"Target server: {server_name}")
    print(f"Original tool name: {original_tool_name}")
    print(f"Arguments: {arguments}")
    
    try :
        result = await asyncio.wait_for(
            session.call_tool(
                original_tool_name,
                arguments=arguments
            ),
            timeout=5
        )
        return result.model_dump(
            mode="json",
            exclude_none = True
        )
    except asyncio.TimeoutError:
        return {
            "isError" : True,
            "error_type" : "TIMEOUT",
            "error" : f"TOOL {tool_name} exceeded the Timeout"
        }
    except Exception as e:
        return {
            "isError" : True,
            "error_type" : "EXECUTION_ERROR",
            "error" : str(e)
        }
        

async def execute_tool(sessions, tool_registry, tool_call):
    try : 
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        return await route_tool(sessions, tool_registry, tool_name, arguments)
    except Exception as e:
        return {
            "isError" : True,
            "error" : str(e)
        }

async def run_agent(
    sessions,
    tool_registry,
    llm_tools,
    user_query
):

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful assistant with access "
                "to finance, math and text tools. "
                "Use the available tools when appropriate. "
                "Use tools for financial calculations. "
                "Stock prices are mock data, not live prices. "
                "Always explicitly disclose this distinction. "
                "If a tool fails, do not invent its result. "
                "Use alternative tools when appropriate. "
                "Continue completing independent tasks when possible. "
                "Clearly disclose any operations that could not be completed. "
                "Do not repeatedly retry an unavailable tool. "
            )
        },
        {
            "role": "user",
            "content": user_query
        }
    ]

    for iteration in range(MAX_ITERATIONS):

        print(f"\n--- Iteration {iteration + 1} ---")

        response = await client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=llm_tools,
            tool_choice="auto",
            reasoning_effort="none"
        )

        assistant_message = response.choices[0].message

        messages.append(
            assistant_message.model_dump(
                exclude_none=True
            )
        )

        if not assistant_message.tool_calls:
            return assistant_message.content

        results = await asyncio.gather(
            *[
                execute_tool(
                    sessions,
                    tool_registry,
                    tool_call
                )
                for tool_call in assistant_message.tool_calls
            ]
        )

        for tool_call, result in zip(
            assistant_message.tool_calls,
            results
        ):
            print("Tool Result:", result)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

    return "Maximum iterations reached."


if __name__ == "__main__":
    asyncio.run(main())
            
            
            