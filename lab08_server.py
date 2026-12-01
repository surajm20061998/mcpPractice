# Untill now we have been doing ->

# Host Application
#       │
#       │ Launch subprocess
#       ▼
#   MCP Server
#       ▲
#       │ stdin / stdout
#       ▼
#   MCP Client

# MacBook
# ┌───────────────────────────────┐
# │                               │
# │ MCP Host                      │
# │     │                         │
# │     │ HTTP :8000              │
# │     ▼                         │
# │ ┌───────────────────────────┐ │
# │ │ Docker Container          │ │
# │ │                           │ │
# │ │ Finance MCP Server        │ │
# │ │      ├── Stock Price      │ │
# │ │      └── Portfolio Value  │ │
# │ └───────────────────────────┘ │
# └───────────────────────────────┘

# Server File for lab 08

from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "remote-finance-sever",
    host = "0.0.0.0",
    port = 8000,
    stateless_http = True,
    json_response = True
)

@mcp.tool()
def get_stock_price(symbol : str) -> float:
    """ Retrieve the mock stock price in USD."""
    
    prices = {
        "AAPL" : 230.0,
        "MSFT" : 420.0,
        "GOOGL" : 175.0
    }
    
    symbol = symbol.strip().upper()
    
    if symbol not in prices:
        raise ValueError(f"Unknows stock symbol {symbol}")
    return prices[symbol]

@mcp.tool()
def calculate_portfolio_value(price : float, quantity : int) -> float :
    """Calculate the total portfolio value"""
    return price*quantity

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
    
    
# What a production deployment architecture could look like 

#  Agent 1       Agent 2       Agent 3
#     │             │             │
#     └─────────────┼─────────────┘
#                   │
#                HTTPS
#                   │
#           API Gateway / LB
#                   │
#         ┌─────────┴─────────┐
#         │                   │
#    MCP Replica 1       MCP Replica 2
#         │                   │
#         └─────────┬─────────┘
#                   │
#             Shared Database