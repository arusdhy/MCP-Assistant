from datetime import datetime
from mcp.server.fastmcp import FastMCP

from file_tools import (
    list_files as list_local_files,
    search_files as search_local_files,
    read_file as read_local_file,
    search_file_contents as search_local_contents
)

# Create the MCP server
mcp = FastMCP("Personal Productivity Assistant")


@mcp.tool()
def get_current_time() -> str:
    """Get the current date and time."""
    return datetime.now().astimezone().strftime(
        "%A, %d %B %Y, %I:%M %p %Z"
    )


@mcp.tool()
def list_files(subfolder: str = "") -> str:
    """List supported documents in the approved folder."""
    return list_local_files(subfolder)


@mcp.tool()
def search_files(query: str, subfolder: str = "") -> str:
    """Search for documents by filename."""
    return search_local_files(query, subfolder)


@mcp.tool()
def read_file(relative_path: str) -> str:
    """Read an approved text or PDF document."""
    return read_local_file(relative_path)


@mcp.tool()
def search_file_contents(
    query: str,
    subfolder: str = ""
) -> str:
    """Search inside approved documents for a word or phrase."""
    return search_local_contents(query, subfolder)


if __name__ == "__main__":
    mcp.run()