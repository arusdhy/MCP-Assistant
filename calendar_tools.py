
from datetime import datetime, date, time, timedelta
from zoneinfo import ZoneInfo

from googleapiclient.discovery import build

from gmail_tools import get_google_credentials


# New Zealand timezone
TIME_ZONE = "Pacific/Auckland"


def get_calendar_service():
    """Authenticate and connect to Google Calendar."""

    creds = get_google_credentials()

    service = build(
        "calendar",
        "v3",
        credentials=creds
    )

    return service


def parse_datetime(value: str) -> datetime:
    """
    Convert an ISO datetime into New Zealand local time.

    Example:
    2026-12-15T14:00
    """

    parsed = datetime.fromisoformat(value)

    timezone = ZoneInfo(TIME_ZONE)

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone)
    else:
        parsed = parsed.astimezone(timezone)

    return parsed

#upcoming events function
def get_upcoming_events(
    start_datetime: str,
    end_datetime: str,
    max_results: int = 20
):
    """Retrieve calendar events within a specified date range."""

    service = get_calendar_service()

    start = parse_datetime(start_datetime)
    end = parse_datetime(end_datetime)

    if end <= start:
        raise ValueError("End time must be after start time.")

    results = service.events().list(
        calendarId="primary",
        timeMin=start.isoformat(),
        timeMax=end.isoformat(),
        maxResults=max(1, min(max_results, 100)),
        singleEvents=True,
        orderBy="startTime"
    ).execute()

    events = results.get("items", [])

    formatted_events = []

    for event in events:

        event_start = event.get("start", {})
        event_end = event.get("end", {})

        formatted_events.append({
            "id": event.get("id"),
            "title": event.get("summary", "Untitled event"),
            "start": event_start.get(
                "dateTime", event_start.get("date")
            ),
            "end": event_end.get(
                "dateTime", event_end.get("date")
            ),
            "location": event.get("location", ""),
            "description": event.get("description", "")
        })

    return formatted_events

#today's schedule function
def get_todays_schedule():
    """Retrieve all events scheduled for today."""

    timezone = ZoneInfo(TIME_ZONE)

    today = datetime.now(timezone).date()

    start = datetime.combine(
        today,
        time.min,
        tzinfo=timezone
    )

    end = start + timedelta(days=1)

    return get_upcoming_events(
        start.isoformat(),
        end.isoformat()
    )

#allows Claude to check when you are free.
def check_availability(
    requested_date: str,
    duration_minutes: int = 60,
    day_start: str = "09:00",
    day_end: str = "17:00"
):
    """Find available time slots on a particular date."""

    if not 1 <= duration_minutes <= 480:
        raise ValueError("Duration must be between 1 and 480 minutes.")

    timezone = ZoneInfo(TIME_ZONE)

    selected_date = date.fromisoformat(requested_date)

    start_time = time.fromisoformat(day_start)
    end_time = time.fromisoformat(day_end)

    if end_time <= start_time:
        raise ValueError("End of working day must be after its start.")

    day_start_dt = datetime.combine(
        selected_date,
        start_time,
        tzinfo=timezone
    )

    day_end_dt = datetime.combine(
        selected_date,
        end_time,
        tzinfo=timezone
    )

    events = get_upcoming_events(
        day_start_dt.isoformat(),
        day_end_dt.isoformat(),
        max_results=100
    )

    busy_periods = []

    for event in events:

        event_start = event["start"]
        event_end = event["end"]

        if "T" in event_start:
            busy_start = parse_datetime(event_start)
            busy_end = parse_datetime(event_end)

        else:
            busy_start = datetime.combine(
                date.fromisoformat(event_start),
                time.min,
                tzinfo=timezone
            )

            busy_end = datetime.combine(
                date.fromisoformat(event_end),
                time.min,
                tzinfo=timezone
            )

        busy_start = max(busy_start, day_start_dt)
        busy_end = min(busy_end, day_end_dt)

        if busy_end > busy_start:
            busy_periods.append((busy_start, busy_end))

    busy_periods.sort(key=lambda period: period[0])

    available_slots = []
    current_time = day_start_dt

    for busy_start, busy_end in busy_periods:

        if busy_start > current_time:

            free_minutes = int(
                (busy_start - current_time).total_seconds() / 60
            )

            if free_minutes >= duration_minutes:
                available_slots.append({
                    "start": current_time.isoformat(),
                    "end": busy_start.isoformat(),
                    "available_minutes": free_minutes
                })

        current_time = max(current_time, busy_end)

    if current_time < day_end_dt:

        free_minutes = int(
            (day_end_dt - current_time).total_seconds() / 60
        )

        if free_minutes >= duration_minutes:
            available_slots.append({
                "start": current_time.isoformat(),
                "end": day_end_dt.isoformat(),
                "available_minutes": free_minutes
            })

    return available_slots

#event creation function

def create_calendar_event(
    summary: str,
    start_datetime: str,
    end_datetime: str,
    description: str = "",
    location: str = ""
):
    """Create an event in the primary Google Calendar."""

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

    service = get_calendar_service()

    event = {
        "summary": summary,
        "description": description,
        "location": location,
        "start": {
            "dateTime": start.isoformat(),
            "timeZone": TIME_ZONE
        },
        "end": {
            "dateTime": end.isoformat(),
            "timeZone": TIME_ZONE
        }
    }

    created_event = service.events().insert(
        calendarId="primary",
        body=event
    ).execute()

    return {
        "status": "created",
        "event_id": created_event["id"],
        "title": created_event.get("summary"),
        "start": created_event["start"].get("dateTime"),
        "end": created_event["end"].get("dateTime"),
        "html_link": created_event.get("htmlLink")
    }
