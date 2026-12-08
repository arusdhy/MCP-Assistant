
import sqlite3
import uuid

from pathlib import Path
from datetime import datetime

from calendar_tools import (
    parse_datetime,
    create_calendar_event
)


DB_NAME = (
    Path(__file__).resolve().parent
    / "calendar_approvals.db"
)


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_calendar_table():
    """Create the calendar approval database."""

    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS calendar_events (
                id TEXT PRIMARY KEY,
                summary TEXT NOT NULL,
                start_datetime TEXT NOT NULL,
                end_datetime TEXT NOT NULL,
                description TEXT,
                location TEXT,
                status TEXT NOT NULL DEFAULT 'pending',
                google_event_id TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def prepare_calendar_event(
    summary,
    start_datetime,
    end_datetime,
    description="",
    location=""
):
    """Prepare an event and save it for approval."""

    summary = summary.strip()

    if not summary:
        raise ValueError("Event title cannot be empty.")

    if len(summary) > 200:
        raise ValueError("Event title is too long.")

    start = parse_datetime(start_datetime)
    end = parse_datetime(end_datetime)

    if end <= start:
        raise ValueError("Event end must be after its start.")

    if (end - start).total_seconds() > 7 * 24 * 60 * 60:
        raise ValueError("Event duration cannot exceed 7 days.")

    if len(description) > 5000:
        raise ValueError("Description is too long.")

    if len(location) > 500:
        raise ValueError("Location is too long.")

    event_id = str(uuid.uuid4())

    create_calendar_table()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO calendar_events (
                id,
                summary,
                start_datetime,
                end_datetime,
                description,
                location,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            event_id,
            summary,
            start.isoformat(),
            end.isoformat(),
            description,
            location,
            "pending",
            datetime.now().astimezone().isoformat()
        ))

    return {
        "event_id": event_id,
        "status": "pending",
        "title": summary,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "location": location,
        "message": "Calendar event prepared. Approval is required before creation."
    }


def approve_calendar_event(event_id, confirmation):
    """Approve a pending event after explicit confirmation."""

    expected_confirmation = f"APPROVE {event_id}"

    if confirmation.strip() != expected_confirmation:
        return {
            "status": "not_approved",
            "message": "Approval confirmation did not match."
        }

    with get_connection() as conn:
        updated = conn.execute("""
            UPDATE calendar_events
            SET status = 'approved'
            WHERE id = ?
            AND status = 'pending'
        """, (event_id,)).rowcount

    if updated != 1:
        return {
            "status": "not_approved",
            "message": "Event does not exist or is no longer pending."
        }

    return {
        "status": "approved",
        "event_id": event_id,
        "message": "Event approved and ready to be added."
    }


def create_approved_calendar_event(event_id):
    """Create an event only if it has been approved."""

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        event = conn.execute("""
            SELECT
                summary,
                start_datetime,
                end_datetime,
                description,
                location
            FROM calendar_events
            WHERE id = ?
            AND status = 'approved'
        """, (event_id,)).fetchone()

        if not event:
            conn.rollback()

            return {
                "status": "not_created",
                "message": "Event does not exist or has not been approved."
            }

        updated = conn.execute("""
            UPDATE calendar_events
            SET status = 'creating'
            WHERE id = ?
            AND status = 'approved'
        """, (event_id,)).rowcount

        if updated != 1:
            conn.rollback()

            return {
                "status": "not_created",
                "message": "Event could not be reserved for creation."
            }

        conn.commit()

    finally:
        conn.close()

    summary, start, end, description, location = event

    try:
        result = create_calendar_event(
            summary=summary,
            start_datetime=start,
            end_datetime=end,
            description=description or "",
            location=location or ""
        )

        with get_connection() as conn:
            conn.execute("""
                UPDATE calendar_events
                SET status = 'created',
                    google_event_id = ?
                WHERE id = ?
                AND status = 'creating'
            """, (result["event_id"], event_id))

        return result

    except Exception as error:

        with get_connection() as conn:
            conn.execute("""
                UPDATE calendar_events
                SET status = 'creation_uncertain'
                WHERE id = ?
                AND status = 'creating'
            """, (event_id,))

        return {
            "status": "creation_uncertain",
            "message": (
                "Calendar creation encountered an error. "
                "Check Google Calendar before retrying to avoid duplicates."
            ),
            "error": str(error)
        }


if __name__ == "__main__":
    create_calendar_table()
    print("Calendar approval database is ready.")
