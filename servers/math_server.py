from mcp.server.fastmcp import FastMCP

mcp = FastMCP("math-server")


@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers."""

    return a + b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""

    return a * b


@mcp.tool()
def percentage_change(
    old_value: float,
    new_value: float
) -> float:
    """Calculate percentage change between two values."""

    if old_value == 0:
        raise ValueError("Old value cannot be zero")

    return ((new_value - old_value) / old_value) * 100


if __name__ == "__main__":
    mcp.run(transport="stdio")