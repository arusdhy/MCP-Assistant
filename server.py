
from datetime import datetime
from mcp.server.fastmcp import FastMCP

from gmail_tools import (
    get_unread_emails,
    search_emails,
    get_email_details,
    archive_email,
    draft_email
)

from email_approval import (
    create_table,
    prepare_email,
    approve_latest_email,
    send_approved_email
)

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


# LOCAL FILE TOOLS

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


# GMAIL TOOLS

@mcp.tool()
def gmail_get_unread_emails(max_results: int = 5):
    """Retrieve unread emails from the connected Gmail account."""
    return get_unread_emails(max_results)


@mcp.tool()
def gmail_search_emails(query: str, max_results: int = 5):
    """Search Gmail using keywords or Gmail search operators."""
    return search_emails(query, max_results)


@mcp.tool()
def gmail_get_email_details(message_id: str):
    """Retrieve the full details of an individual email."""
    return get_email_details(message_id)


@mcp.tool()
def gmail_archive_email(message_id: str):
    """Archive a specific email after the user requests it."""
    return archive_email(message_id)


@mcp.tool()
def gmail_create_draft(to: str, subject: str, body: str):
    """Create an email draft in Gmail without sending it."""
    return draft_email(to, subject, body)


@mcp.tool()
def gmail_prepare_email(
    recipient: str,
    subject: str,
    body: str
):
    """Prepare an email and save it for the user to review and approve locally. Does not send."""
    return prepare_email(recipient, subject, body)


@mcp.tool()
def gmail_approve_email():
    """Approve the latest pending email after explicit user approval."""
    return approve_latest_email()


@mcp.tool()
def gmail_send_approved_email(email_id: str):
    """Send an email only if the user has already approved it through the separate local approval program."""
    return send_approved_email(email_id)


if __name__ == "__main__":
    create_table()
    mcp.run()
