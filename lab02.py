from openai import OpenAI
from dotenv import load_dotenv
import os
import json


load_dotenv()

client = OpenAI()
MODEL = os.environ["OPENAI_MODEL"]

def printAllAvailableModels() : 
    models = client.models.list()
    for model in sorted(models.data, key = lambda m:m.id):
        print(model.id)
        
def get_stock_price(symbol : str) : 
    prices = {
        "AAPL" : 230.0,
        "MSFT" : 420.0,
        "GOOGL" : 175.0
    }
    return prices.get(symbol)

def calculate_portfolio_value(price: float, quantity: int):
    return price*quantity

def execute_tool(tool_call):
    tool_name = tool_call["name"]
    arguments = tool_call["arguments"]
    
    if tool_name not in TOOL_REGISTRY:
        return {
            "success" : False,
            "error" : f"Unknown tool : {tool_name}"
        }
    function = TOOL_REGISTRY[tool_name]
    
    try:
        result = function(**arguments)
        return {
            "success" : True,
            "result" : result
        }
    except TypeError as e:
        return {
            "success" : False,
            "error" : str(e) 
        }
        

TOOL_REGISTRY = {
    "get_stock_price" : get_stock_price,
    "calculate_portfolio_value" : calculate_portfolio_value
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

messages = [
    {
        "role" : "user",
        "content" : "What is the total value of my 20 Apple shares?"
    }
]

response = client.chat.completions.create(
    model = MODEL,
    messages = messages,
    tools = TOOLS,
    tool_choice = "auto",
    reasoning_effort="none"
)

print(response.model_dump_json(indent=2))

assistant_messages = response.choices[0].message
if assistant_messages.tool_calls : 
    tool_call = assistant_messages.tool_calls[0]
    tool_name = tool_call.function.name
    arguments = json.loads(
        tool_call.function.arguments
    )
    
    print("Tool Call ID : ", tool_call.id)
    print("Tool name : ", tool_name)
    print("Arguments : ", arguments)
    print("Argument types : ", type(arguments))

    tool_request = {
        "name" : tool_name,
        "arguments" : arguments
    }
    
    result = execute_tool(tool_request)
    print("Tool Execution Result : ", result)    
    
    # See after step 6 what is to be done
    
    messages.append(assistant_messages.model_dump(exclude_none=True))
    messages.append({
        "role" : "tool",
        "tool_call_id" : tool_call.id,
        "content" : json.dumps(result)
    })
    
    print("\nUpdated conversation history:")
    print(json.dumps(messages, indent=2))
    
    final_response = client.chat.completions.create(
        model = MODEL,
        messages = messages,
        tools = TOOLS,
        tool_choice ="none",
        reasoning_effort="none"
    )
    
    print("\nFinal Answer:")
    print(final_response.choices[0].message.content)
    
    
    
    
#  USER
#    │
#    │ What is Apple's stock price?
#    ▼
# ┌───────────────────────────────┐
# │ LLM Inference #1              │
# │                               │
# │ Input: messages + schemas     │
# │ Output: structured tool call  │
# └───────────────┬───────────────┘
#                 │
#                 ▼
#       get_stock_price("AAPL")
#                 │
#                 ▼
# ┌───────────────────────────────┐
# │ Local Python application      │
# │                               │
# │ 1. Deserialize arguments      │
# │ 2. Look up TOOL_REGISTRY       │
# │ 3. Execute Python function    │
# │ 4. Serialize result           │
# │ 5. Update messages             │
# └───────────────┬───────────────┘
#                 │
#                 │ Updated conversation
#                 ▼
# ┌───────────────────────────────┐
# │ LLM Inference #2              │
# │                               │
# │ Input: conversation + result  │
# │ Output: natural language      │
# └───────────────┬───────────────┘
#                 │
#                 ▼
#        Apple is priced at $230.