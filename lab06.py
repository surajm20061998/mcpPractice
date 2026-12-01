# Complete Flow to keep in mind

# User Query
#     │
#     ▼
# Discover MCP Tools
#     │
#     ▼
# Convert MCP Schemas
#     │
#     ▼
# LLM Inference #1
#     │
#     │ get_stock_price("MSFT")
#     ▼
# MCP Client
#     │
#     ▼
# MCP Server
#     │
#     │ 420.0
#     ▼
# Append Tool Result
#     │
#     ▼
# LLM Inference #2
#     │
#     │ calculate_portfolio_value(420.0, 15)
#     ▼
# MCP Client
#     │
#     ▼
# MCP Server
#     │
#     │ 6300.0
#     ▼
# Append Tool Result
#     │
#     ▼
# LLM Inference #3
#     │
#     ▼
# Final Answer



import asyncio
import sys
import os
import json

from pathlib import Path
from openai import AsyncOpenAI
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()

client = AsyncOpenAI()
MODEL = os.environ["OPENAI_MODEL"]
MAX_ITERATIONS = 10

# Convert MCP tool schemas into LLM-compatible schemas
def convert_mcp_tools_to_llm_tools(mcp_tools):

    llm_tools = []

    for tool in mcp_tools:

        llm_tools.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema
            }
        })

    return llm_tools

# Execute an LLM-requested tool through MCP
async def execute_tool(session, tool_call):

    tool_name = tool_call.function.name

    arguments = json.loads(
        tool_call.function.arguments
    )

    result = await session.call_tool(
        tool_name,
        arguments=arguments
    )

    return result.model_dump(
        mode="json",
        exclude_none=True
    )
    
# Agentic Orchestration
async def run_agent(session, llm_tools, user_query):
    messages = [
        {
            "role" : "system",
            "content" : (
                "You are a financial assistant. "
                "Use the available tools for stock prices "
                "and portfolio calculations. "
                "The stock prices are mock data. "
                "Do not invent stock prices."
            )
        },
        {
            "role" : "user",
            "content" : user_query
        }
    ]
    
    for iteration in range(MAX_ITERATIONS):
        print(f"\n--- Iteration {iteration + 1} ---")
        
        response = await client.chat.completions.create(
            model = MODEL,
            messages = messages,
            tools = llm_tools,
            tool_choice = "auto",
            reasoning_effort = "none"
        )
        
        assistant_message = response.choices[0].message
        messages.append(
            assistant_message.model_dump(
                exclude_none=True
            )
        )
        
        # No tool calls means the LLM has finished
        if not assistant_message.tool_calls:
            return assistant_message.content
        
        for tool_call in assistant_message.tool_calls:
            result = await execute_tool(
                session,
                tool_call
            )
            print("Tool Result: ", result)
            
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })
    return "Maximum iterations reached."
    
async def main() :
    server_path = (
        Path(__file__).resolve().with_name("lab04.py")
    )
    
    server_params = StdioServerParameters(
    command=sys.executable,
    args=[str(server_path)])
    
    # Establish transport
    async with stdio_client(server_params) as (read, write):
        # Establish MCP session
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            print("MCP session initialized")
            
            tools_result = await session.list_tools()
            
            # Convert tool schemas
            llm_tools = convert_mcp_tools_to_llm_tools(tools_result.tools)
            
            print("\nDiscovered Tools:")
            for tool in llm_tools:
                print(tool["function"]["name"])
                
            user_query = input("\nEnter your query:\n")
            
            #Run agentic loop
            answer = await run_agent(
                session, llm_tools, user_query
            )
            
            print("\nFinal Answer\n")
            print(answer)
            
if __name__ == "__main__":
    asyncio.run(main())
            
        
    
        