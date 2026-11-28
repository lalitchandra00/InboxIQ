
from googleapiclient.discovery import build
from gmail_integration.auth import get_credentials


def fetch_emails(max_results=10):
    credentials = get_credentials()

    if not credentials:
        raise Exception("Gmail is not connected. Please authenticate first.")

    service = build("gmail", "v1", credentials=credentials)

    results = service.users().messages().list(
        userId="me",
        maxResults=max_results
    ).execute()

    messages = results.get("messages", [])

    emails = []

    for message in messages:
        email_data = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        emails.append(email_data)

    return emails
