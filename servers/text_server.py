from mcp.server.fastmcp import FastMCP

mcp = FastMCP("text-server")


@mcp.tool()
def count_words(text: str) -> int:
    """Count whitespace-separated words in a text."""

    return len(text.split())


@mcp.tool()
def uppercase(text: str) -> str:
    """Convert text to uppercase."""

    return text.upper()


@mcp.tool()
def reverse_text(text: str) -> str:
    """Reverse the characters in a string."""

    return text[::-1]


if __name__ == "__main__":
    mcp.run(transport="stdio")