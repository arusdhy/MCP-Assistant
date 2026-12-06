
from email_approval import get_connection, create_table


def review_pending_emails():
    create_table()

    with get_connection() as conn:
        emails = conn.execute("""
            SELECT id, recipient, subject, body
            FROM emails
            WHERE status = 'pending'
        """).fetchall()

    if not emails:
        print("No emails waiting for approval.")
        return

    for email in emails:
        email_id, recipient, subject, body = email

        print("\n" + "=" * 50)
        print("EMAIL WAITING FOR APPROVAL")
        print("=" * 50)

        print(f"ID: {email_id}")
        print(f"To: {recipient}")
        print(f"Subject: {subject}")
        print("\nMessage:")
        print(body)

        print("\n" + "=" * 50)

        decision = input(
            f"\nType APPROVE {email_id} to approve, "
            f"or REJECT {email_id} to reject: "
        ).strip()

        if decision == f"APPROVE {email_id}":
            with get_connection() as conn:
                updated = conn.execute("""
                    UPDATE emails
                    SET status = 'approved'
                    WHERE id = ? AND status = 'pending'
                """, (email_id,)).rowcount

            if updated == 1:
                print("Email approved.")
            else:
                print("Email could not be approved. Check its status.")
        elif decision == f"REJECT {email_id}":
            with get_connection() as conn:
                updated = conn.execute("""
                    UPDATE emails
                    SET status = 'rejected'
                    WHERE id = ? AND status = 'pending'
                """, (email_id,)).rowcount

            if updated == 1:
                print("Email rejected.")
            else:
                print("Email could not be rejected. Check its status.")
        else:
            print("Invalid confirmation. Email remains pending.")


if __name__ == "__main__":
    review_pending_emails()
