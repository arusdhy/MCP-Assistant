
from calendar_tools import (
    get_calendar_service,
    get_todays_schedule,
    get_upcoming_events,
    check_availability
)


print("\n========== CALENDAR CONNECTION ==========")

service = get_calendar_service()

print("Successfully connected to Google Calendar.")


print("\n========== TODAY'S SCHEDULE ==========")

events = get_todays_schedule()

if events:
    for event in events:
        print(event)
else:
    print("No events scheduled today.")


print("\n========== UPCOMING EVENTS ==========")

events = get_upcoming_events(
    "2026-12-07T00:00:00",
    "2026-12-14T00:00:00"
)

for event in events:
    print(event)


print("\n========== AVAILABILITY ==========")

slots = check_availability(
    requested_date="2026-12-09",
    duration_minutes=60
)

for slot in slots:
    print(slot)
