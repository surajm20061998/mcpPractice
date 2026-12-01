def get_stock_price(symbol : str) : 
    prices = {
        "AAPL" : 230.0,
        "MSFT" : 420.0,
        "GOOGL" : 175.0
    }
    
    return prices.get(symbol)

def calculate_portfolio_value(price: float, quantity: int):
    return price*quantity

TOOL_REGISTRY = {
    "get_stock_price" : get_stock_price,
    "calculate_portfolio_value" : calculate_portfolio_value
}

llm_response = {
    "name" : "get_stock_price",
    "arguments" : {
        "symbol" : "AAPL"
    }
}

llm_response2 = {
    "name" : "calculate_portfolio_value",
    "arguments" : {
        "price" : 420.0,
        "quantity" : 15
    }
}

def execute_tool(tool_call):
    tool_name = tool_call["name"]
    arguments = tool_call["arguments"]
    
    if tool_name not in TOOL_REGISTRY:
        raise ValueError(f"Unknown tool: {tool_name}")
    
    function = TOOL_REGISTRY[tool_name]
    result = function(**arguments)
    return result

# result = execute_tool(llm_response2)
# print (result)

apple_price = execute_tool(llm_response)
quantity = 20
llm_response3 = {
    "name" : "calculate_portfolio_value",
    "arguments" : {
        "price" : apple_price,
        "quantity" : quantity
    }
}

llm_response4 = {
    "name": "delete_database",
    "arguments": {}
}

llm_response5 = {
    "name": "get_stock_price",
    "arguments": {
        "ticker": "AAPL"
    }
}

result = execute_tool(llm_response5)
print(result)