
import sqlite3
from pathlib import Path

# Use the same database as calendar_approval.py
DB_PATH = Path(__file__).resolve().parent / "calendar_approvals.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def review_pending_calendar_events():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                id,
                summary,
                start_datetime,
                end_datetime,
                description,
                location,
                created_at
            FROM calendar_events
            WHERE status = 'pending'
            ORDER BY created_at ASC
        """)

        events = cursor.fetchall()

        if not events:
            print("\nNo calendar events are waiting for approval.")
            return

        for event in events:
            (
                event_id,
                summary,
                start_datetime,
                end_datetime,
                description,
                location,
                created_at
            ) = event

            print("\n" + "=" * 55)
            print("CALENDAR EVENT WAITING FOR APPROVAL")
            print("=" * 55)

            print(f"ID: {event_id}")
            print(f"Event: {summary}")
            print(f"Start: {start_datetime}")
            print(f"End: {end_datetime}")
            print(f"Description: {description or 'None'}")
            print(f"Location: {location or 'None'}")
            print(f"Created: {created_at}")

            print("\nTo approve, type:")
            print(f"APPROVE {event_id}")

            print("\nTo reject, type:")
            print(f"REJECT {event_id}")

            confirmation = input("\nYour decision: ").strip()

            if confirmation == f"APPROVE {event_id}":
                cursor.execute("""
                    UPDATE calendar_events
                    SET status = 'approved'
                    WHERE id = ?
                    AND status = 'pending'
                """, (event_id,))

                if cursor.rowcount == 1:
                    connection.commit()
                    print("\nEvent approved.")
                else:
                    connection.rollback()
                    print("\nEvent was not approved. Its status may have changed.")

            elif confirmation == f"REJECT {event_id}":
                cursor.execute("""
                    UPDATE calendar_events
                    SET status = 'rejected'
                    WHERE id = ?
                    AND status = 'pending'
                """, (event_id,))

                if cursor.rowcount == 1:
                    connection.commit()
                    print("\nEvent rejected.")
                else:
                    connection.rollback()
                    print("\nEvent was not rejected. Its status may have changed.")

            else:
                print("\nNo change made. Event remains pending.")

    finally:
        connection.close()


if __name__ == "__main__":
    review_pending_calendar_events()
