
import sqlite3
import uuid
from datetime import datetime
from email.utils import parseaddr
from gmail_tools import send_email
from pathlib import Path

DB_NAME = Path(__file__).resolve().parent / "email_approvals.db"

def get_connection():
    return sqlite3.connect(DB_NAME)


def create_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS emails (
                id TEXT PRIMARY KEY,
                recipient TEXT NOT NULL,
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def validate_email(recipient, subject, body):
    recipient = recipient.strip()
    subject = subject.strip()

    # Check required fields
    if not recipient or not subject or not body.strip():
        raise ValueError("Recipient, subject and message cannot be empty.")

    # Prevent newline characters in email headers
    if "\r" in recipient or "\n" in recipient:
        raise ValueError("Invalid recipient address.")
    if "\r" in subject or "\n" in subject:
        raise ValueError("Subject cannot contain newline characters.")

    # Check email address format
    if parseaddr(recipient)[1] != recipient or "@" not in recipient:
        raise ValueError("Please provide a valid email address.")

    # Set maximum lengths
    if len(recipient) > 254:
        raise ValueError("Email address is too long.")
    if len(subject) > 200:
        raise ValueError("Subject is too long. Maximum 200 characters.")
    if len(body) > 20000:
        raise ValueError("Message is too long. Maximum 20,000 characters.")
    return recipient, subject, body


def prepare_email(recipient, subject, body):
    recipient, subject, body = validate_email(
        recipient, subject, body
    )
    email_id = str(uuid.uuid4())

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO emails
            (id, recipient, subject, body, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            email_id,
            recipient,
            subject,
            body,
            "pending",
            datetime.now().isoformat()
        ))

    return {
        "id": email_id,
        "status": "pending",
        "message": "Email prepared and waiting for your approval."
    }


def approve_latest_email():
    """Approve the latest pending email."""
    with get_connection() as conn:
        email = conn.execute("""
            SELECT id
            FROM emails
            WHERE status = 'pending'
            ORDER BY created_at DESC
            LIMIT 1
        """).fetchone()
        if not email:
            return {
                "status": "not_approved",
                "message": "No pending emails found."
            }
        email_id = email[0]
        updated = conn.execute("""
            UPDATE emails
            SET status = 'approved'
            WHERE id = ? AND status = 'pending'
        """, (email_id,)).rowcount
    if updated != 1:
        return {
            "status": "not_approved",
            "message": "Email could not be approved."
        }
    return {
        "status": "approved",
        "email_id": email_id,
        "message": "Email approved and ready to send."
    }


def approve_email_in_chat(email_id, confirmation):
    """Approve an email through Claude after explicit confirmation."""
    expected_confirmation = f"APPROVE {email_id}"
    if confirmation.strip() != expected_confirmation:
        return {
            "status": "not_approved",
            "message": "Approval confirmation did not match."
        }

    with get_connection() as conn:
        updated = conn.execute("""
            UPDATE emails
            SET status = 'approved'
            WHERE id = ? AND status = 'pending'
        """, (email_id,)).rowcount

    if updated != 1:
        return {
            "status": "not_approved",
            "message": "Email does not exist or is no longer pending."
        }

    return {
        "status": "approved",
        "email_id": email_id,
        "message": "Email approved. It is now ready to send."
    }


def send_approved_email(email_id):
    # First, check that the email has been approved.
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        email = conn.execute("""
            SELECT recipient, subject, body
            FROM emails
            WHERE id = ? AND status = 'approved'
        """, (email_id,)).fetchone()

        if not email:
            return {
                "status": "not_sent",
                "message": "Email does not exist or has not been approved."
            }

        # Reserve the email so it cannot be sent twice.
        updated = conn.execute("""
            UPDATE emails
            SET status = 'sending'
            WHERE id = ? AND status = 'approved'
        """, (email_id,)).rowcount

        if updated != 1:
            return {
                "status": "not_sent",
                "message": "Email could not be reserved for sending."
            }

    recipient, subject, body = email

    try:
        result = send_email(recipient, subject, body)

        with get_connection() as conn:
            conn.execute("""
                UPDATE emails
                SET status = 'sent'
                WHERE id = ? AND status = 'sending'
            """, (email_id,))

        return {
            "status": "sent",
            "message_id": result["message_id"],
            "recipient": recipient,
            "subject": subject
        }

    except Exception as error:
        with get_connection() as conn:
            conn.execute("""
                UPDATE emails
                SET status = 'send_uncertain'
                WHERE id = ? AND status = 'sending'
            """, (email_id,))

        return {
            "status": "send_uncertain",
            "message": "Sending encountered an error. Check Gmail before retrying.",
            "error": str(error)
        }



if __name__ == "__main__":
    create_table()
    print("Email approval database is ready.")

