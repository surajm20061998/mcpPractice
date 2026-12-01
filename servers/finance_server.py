from mcp.server.fastmcp import FastMCP

mcp = FastMCP("finance-server")

@mcp.tool()
def get_stock_price(symbol: str) -> float:
    """Get the mock stock price in USD for a ticker symbol."""
    prices = {
        "AAPL": 230.0,
        "MSFT": 420.0,
        "GOOGL": 175.0
    }
    symbol = symbol.upper()
    if symbol not in prices:
        raise ValueError(f"Stock symbol {symbol} not found")
    return prices[symbol]

@mcp.tool()
def calculate_portfolio_value(
    price: float,
    quantity: int
) -> float:
    """Calculate the total value of a stock holding."""
    return price * quantity

@mcp.tool()
def calculate_profit(
    buy_price: float,
    sell_price: float,
    quantity: int
) -> float:
    """Calculate the profit or loss from selling shares."""
    return (sell_price - buy_price) * quantity

if __name__ == "__main__":
    mcp.run(transport="stdio")