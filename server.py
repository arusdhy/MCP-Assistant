import task_tools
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
    send_approved_email
)

from file_tools import (
    list_files as list_local_files,
    search_files as search_local_files,
    read_file as read_local_file,
    search_file_contents as search_local_contents
)

# GOOGLE CALENDAR TOOLS

from calendar_tools import (
    get_upcoming_events,
    get_todays_schedule,
    check_availability
)

from calendar_approval import (
    create_calendar_table,
    prepare_calendar_event,
    create_approved_calendar_event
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
    """
    Archive an email by removing its INBOX label.

    Only call this tool when the user has explicitly requested
    that this specific email be archived.
    Do not archive emails based on your own suggestions.
    """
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
def gmail_send_approved_email(email_id: str):
    """Send an email only if the user has already approved it through the separate local approval program."""
    return send_approved_email(email_id)


# GOOGLE CALENDAR TOOLS


@mcp.tool()
def calendar_get_todays_schedule():
    """Retrieve all events scheduled for today in the primary Google Calendar."""

    return get_todays_schedule()


@mcp.tool()
def calendar_get_upcoming_events(
    start_datetime: str,
    end_datetime: str,
    max_results: int = 20
):
    """
    Retrieve Google Calendar events between two dates.

    Datetimes should use ISO 8601 format.
    Example: 2026-12-15T09:00
    """

    return get_upcoming_events(
        start_datetime,
        end_datetime,
        max_results
    )


@mcp.tool()
def calendar_check_availability(
    requested_date: str,
    duration_minutes: int = 60,
    day_start: str = "09:00",
    day_end: str = "17:00"
):
    """
    Find available time slots on a particular date.

    Uses New Zealand local time.
    Date format: YYYY-MM-DD.
    """

    return check_availability(
        requested_date,
        duration_minutes,
        day_start,
        day_end
    )


@mcp.tool()
def calendar_prepare_event(
    summary: str,
    start_datetime: str,
    end_datetime: str,
    description: str = "",
    location: str = ""
):
    """
    Prepare a Google Calendar event for approval.

    This does NOT create the event.
    The event is saved as pending until explicitly approved.
    """

    return prepare_calendar_event(
        summary,
        start_datetime,
        end_datetime,
        description,
        location
    )
@mcp.tool()
def calendar_create_approved_event(event_id: str):
    """
    Create a Google Calendar event that has already been approved.

    Cannot create pending or unapproved events.
    """

    return create_approved_calendar_event(event_id)


# =========================================
# TASK MANAGEMENT TOOLS
# =========================================

@mcp.tool()
def create_task(description: str, due_date: str = None) -> str:
    """Create a new task with an optional due date.

    Due date must use YYYY-MM-DD format.
    """
    return task_tools.create_task(description, due_date)


@mcp.tool()
def list_tasks(status: str = "pending") -> str:
    """List tasks. Status can be pending, completed or all."""
    return task_tools.list_tasks(status)


@mcp.tool()
def complete_task(task_id: int) -> str:
    """Mark a task as completed using its task ID."""
    return task_tools.complete_task(task_id)


@mcp.tool()
def delete_task(task_id: int) -> str:
    """Permanently delete a task using its task ID."""
    return task_tools.delete_task(task_id)


if __name__ == "__main__":
    create_table()
    create_calendar_table()
    mcp.run()
