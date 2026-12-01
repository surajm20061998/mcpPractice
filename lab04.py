# Lab 03 Architecture

# ┌───────────────────────────────┐
# │      Python Application       │
# │                               │
# │  Agentic Loop                 │◄──────► LLM
# │  TOOLS                        │
# │  TOOL_REGISTRY                │
# │  execute_tool()               │
# │                               │
# │  get_stock_price()            │
# │  calculate_portfolio_value()  │
# └───────────────────────────────┘

# Lab 04 MCP architecture

# ┌─────────────────────────┐
# │      Host Application   │◄──────► LLM
# │                         │
# │      Agentic Loop       │
# │      MCP Client         │
# └────────────┬────────────┘
#              │
#              │ MCP Protocol
#              │
# ┌────────────▼────────────┐
# │       MCP Server        │
# │                         │
# │ get_stock_price()       │
# │ calculate_portfolio...()│
# └─────────────────────────┘

# Goal - Build MCP Server
import logging
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.DEBUG)
mcp = FastMCP("finance-server")

# Mcp tool registeration
@mcp.tool()
def get_stock_price(symbol : str) -> float:
    """
    Get the mock stock prices in USD for a given ticker symbol.
    For now the supported symbols are AAPL, MSFT, GOOGL
    """
    logging.info(f"Received tool request for {symbol}")
    prices = {
        "AAPL" : 230.0,
        "MSFT" : 420.0,
        "GOOGL" : 175.0
    }
    symbol = symbol.upper()
    if symbol not in prices:
        raise ValueError(f"Stock symbol {symbol} not found")
    result = prices[symbol]
    logging.info(f"Returning stock price: {result}")
    return result

@mcp.tool()
def calculate_portfolio_value(price : float, quantity : int) -> float :
    """
    Calculate the total portfolio walue using the price per share in USD
    """
    
    return price*quantity

@mcp.tool()
def calculate_profit(
    buy_price: float,
    sell_price: float,
    quantity: int
) -> float:
    """
    Calculate the total profit or loss from selling shares.
    """
    return (sell_price - buy_price) * quantity


if __name__ == "__main__":
    mcp.run(transport="stdio")


