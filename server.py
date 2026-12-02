
from datetime import datetime
from mcp.server.fastmcp import FastMCP

# Create the MCP server
mcp = FastMCP("Personal Productivity Assistant")


@mcp.tool()
def get_current_time() -> str:
    """Get the current date and time."""
    return datetime.now().astimezone().strftime(
        "%A, %d %B %Y, %I:%M %p %Z"
    )


if __name__ == "__main__":
    mcp.run()
