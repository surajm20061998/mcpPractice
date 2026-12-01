# Objective : Transform lab02 implementation into something like an agent that can dynamically 
# decide which tools to use, execute multiple tools, process their results, and repeat the process
# until it has an answer

# Things to learn
# 1. Agentic Orchestration
# 2. Sequential vs independent tool calls
# 3. Conversation State Management across multiple iterations
# 4. Tool execution error recovery
# 5. Agent Termination Conditions and Guardrails


from openai import OpenAI
from dotenv import load_dotenv
import os
import json

load_dotenv()

client = OpenAI()
MODEL = os.environ["OPENAI_MODEL"]
MAX_ITERATIONS = 10


def get_stock_price(symbol: str):
    prices = {
        "AAPL": 230.0,
        "MSFT": 420.0,
        "GOOGL": 175.0
    }
    symbol = symbol.upper()
    if symbol not in prices:
        raise ValueError(f"Stock symbol {symbol} not found")
    return prices[symbol]

def calculate_portfolio_value(price: float, quantity: int):
    return price * quantity

TOOL_REGISTRY = {
    "get_stock_price": get_stock_price,
    "calculate_portfolio_value": calculate_portfolio_value
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_stock_price",
            "description": "Get the mock stock price in USD for a stock ticker symbol.",
            "parameters": {
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Stock ticker symbol, such as AAPL or MSFT"
                    }
                },
                "required": ["symbol"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_portfolio_value",
            "description": "Calculate the total value of shares using price per share and quantity.",
            "parameters": {
                "type": "object",
                "properties": {
                    "price": {
                        "type": "number",
                        "description": "Price per share in USD"
                    },
                    "quantity": {
                        "type": "integer",
                        "description": "Number of shares owned"
                    }
                },
                "required": ["price", "quantity"],
                "additionalProperties": False
            }
        }
    }
]


def execute_tool(tool_call):
    tool_name = tool_call["name"]
    arguments = tool_call["arguments"]
    
    if tool_name not in TOOL_REGISTRY:
        return {
            "success" : False,
            "error" : f"Unknown tool : {tool_name}"
        }
        
    function = TOOL_REGISTRY[tool_name]
    try : 
        result = function(**arguments)
        return {
            "success" : True,
            "result" : result
        }
    except (TypeError, ValueError) as e:
        return {
            "success" : False,
            "error" : str(e)
        }

def run_agent(user_prompt) : 
    messages = [
        {
            "role" : "system",
            "content" : (
                "You are a financial assistant with mock stock data. "
                "Use get_stock_price to retrieve stock prices. "
                "Use calculate_portfolio_value for portfolio calculations. "
                "Do not invent mmissing stock prices. "
            )
        },
        {
            "role" : "user",
            "content" : user_prompt
        }
    ]
    
    for iteration in range(MAX_ITERATIONS):
        print(f"\n========== Iteration {iteration + 1} ==========")
        
        response = client.chat.completions.create(
            model = MODEL,
            messages = messages,
            tools = TOOLS,
            tool_choice = "auto",
            reasoning_effort = "none"
        )
        
        assistant_message = response.choices[0].message
        
        messages.append(assistant_message.model_dump(exclude_none=True))
        
        if not assistant_message.tool_calls:
            return assistant_message.content
        
        for tool_call in assistant_message.tool_calls:
            tool_name = tool_call.function.name
            arguments = json.loads(
                tool_call.function.arguments
            )
            print("Tool Call ID:", tool_call.id)
            print("Tool Name:", tool_name)
            print("Arguments:", arguments)
            tool_request = {
                "name": tool_name,
                "arguments": arguments
            }
            result = execute_tool(tool_request)
            print("Tool Result:", result)

            # 5. Append tool result
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })
    return "Agent stopped: maximum iterations reached."


if __name__ == "__main__":
    answer = run_agent(
        "What is the total value of my 20 Apple Shares?"
    )
    print("\n========== Final Answer ==========")
    print(answer)