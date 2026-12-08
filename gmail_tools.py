import base64
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from email.mime.text import MIMEText

# Gmail access for reading, sending, drafting, and modifying messages.
SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/calendar.events.owned"
]
# Get the folder containing this Python file
BASE_DIR = Path(__file__).resolve().parent
# File locations
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"


def send_email(to, subject, body):
    """Send an email through Gmail."""

    service = get_gmail_service()

    message = MIMEText(body)
    message["to"] = to
    message["subject"] = subject

    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode()

    result = service.users().messages().send(
        userId="me",
        body={"raw": encoded_message}
    ).execute()

    return {
        "status": "sent",
        "message_id": result["id"],
        "recipient": to,
        "subject": subject
    }


def archive_email(message_id):
    """Archive an email by removing it from the inbox."""
    service = get_gmail_service()
    service.users().messages().modify(
        userId="me",
        id=message_id,
        body={"removeLabelIds": ["INBOX"]}
    ).execute()
    return {
        "status": "archived",
        "message_id": message_id,
        "message": "Email successfully archived."
    }


# Create a function to draft an email in Gmail
def draft_email(to, subject, body):
    """Create an email draft in Gmail."""

    service = get_gmail_service()

    message = MIMEText(body)

    message["to"] = to
    message["subject"] = subject

    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode()

    draft = {
        "message": {
            "raw": encoded_message
        }
    }

    result = service.users().drafts().create(
        userId="me",
        body=draft
    ).execute()

    return {
        "status": "Draft created",
        "draft_id": result["id"],
        "recipient": to,
        "subject": subject
    }


def get_google_credentials():
    """Authenticate with Google and return authorised credentials."""
    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE),
                SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

    return creds


def get_gmail_service():
    """Authenticate and connect to Gmail."""
    creds = get_google_credentials()
    service = build(
        "gmail",
        "v1",
        credentials=creds
    )

    return service


#Retrieve your unread emails function

def get_unread_emails(max_results=5):
    """Retrieve the user's unread emails."""

    service = get_gmail_service()

    # Search Gmail for unread messages
    results = service.users().messages().list(
        userId="me",
        q="is:unread",
        maxResults=max_results
    ).execute()

    messages = results.get("messages", [])

    if not messages:
        return "You have no unread emails."

    # Retrieve details for each email
    emails = []

    for message in messages:
        email = get_email_details(message["id"])
        emails.append(email)

    return emails


#Retrieve the actual contents of an email function 2:

def get_email_details(message_id):
    """Retrieve the contents of an individual email."""

    service = get_gmail_service()

    # Request the full email
    message = service.users().messages().get(
        userId="me",
        id=message_id,
        format="full"
    ).execute()

    # Get email headers
    headers = message["payload"].get("headers", [])

    email_data = {}

    for header in headers:
        name = header["name"].lower()

        if name in ["from", "to", "subject", "date"]:
            email_data[name] = header["value"]

    # Get the email body
    def extract_body(payload):

        body = payload.get("body", {}).get("data")

        # Look for plain text
        if body and payload.get("mimeType") == "text/plain":
            decoded = base64.urlsafe_b64decode(body)
            return decoded.decode("utf-8", errors="replace")

        # Check nested email parts
        for part in payload.get("parts", []):
            result = extract_body(part)

            if result:
                return result

        return ""

    email_data["body"] = extract_body(message["payload"])

    email_data["id"] = message_id

    return email_data


#Search emails using keywords Function 3:

def search_emails(query, max_results=5):
    """Search Gmail using a Gmail search query."""

    service = get_gmail_service()

    results = service.users().messages().list(
        userId="me",
        q=query,
        maxResults=max_results
    ).execute()

    messages = results.get("messages", [])

    if not messages:
        return "No matching emails found."

    emails = []

    for message in messages:
        email = get_email_details(message["id"])
        emails.append(email)

    return emails