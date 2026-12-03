
import base64

from email.message import EmailMessage
from email.utils import formatdate, make_msgid

from googleapiclient.discovery import build

from gmail_integration.auth import get_credentials


def _service():

    credentials = get_credentials()

    if not credentials:
        raise RuntimeError(
            "Gmail is not connected. Please authenticate first."
        )

    return build("gmail", "v1", credentials=credentials)


def _profile_email(service):

    profile = service.users().getProfile(userId="me").execute()

    return profile.get("emailAddress", "")


def _reply_metadata(service, gmail_message_id):

    message = service.users().messages().get(
        userId="me",
        id=gmail_message_id,
        format="metadata",
        metadataHeaders=["Message-ID", "References"]
    ).execute()

    headers = {
        header["name"].lower(): header["value"]
        for header in message.get("payload", {}).get("headers", [])
    }

    return {
        "thread_id": message.get("threadId"),
        "message_id": headers.get("message-id"),
        "references": headers.get("references"),
    }


def _build_raw(to, subject, body, sender, reply=None):

    message = EmailMessage()

    if to:
        message["To"] = to

    message["Subject"] = subject or ""

    if sender:
        message["From"] = sender

    message["Date"] = formatdate(localtime=True)
    message["Message-ID"] = make_msgid()

    if reply:
        original_id = reply.get("message_id")

        if original_id:
            message["In-Reply-To"] = original_id

            references = reply.get("references")

            if references:
                message["References"] = f"{references} {original_id}"
            else:
                message["References"] = original_id

    message.set_content(body or "")

    return base64.urlsafe_b64encode(message.as_bytes()).decode()


def send_email(to, subject, body, reply_to_gmail_id=None):
    """Send an email through Gmail and return its identifiers."""

    if not to:
        raise ValueError("Recipient email address is required.")

    service = _service()
    sender = _profile_email(service)

    reply = None

    if reply_to_gmail_id:
        reply = _reply_metadata(service, reply_to_gmail_id)

    raw = _build_raw(to, subject, body, sender, reply)

    request_body = {"raw": raw}

    if reply and reply.get("thread_id"):
        request_body["threadId"] = reply["thread_id"]

    sent = service.users().messages().send(
        userId="me",
        body=request_body
    ).execute()

    return {
        "id": sent.get("id"),
        "thread_id": sent.get("threadId"),
        "sender": sender,
    }


def create_draft(to, subject, body, reply_to_gmail_id=None):
    """Create a Gmail draft and return its identifiers."""

    service = _service()
    sender = _profile_email(service)

    reply = None

    if reply_to_gmail_id:
        reply = _reply_metadata(service, reply_to_gmail_id)

    raw = _build_raw(to, subject, body, sender, reply)

    message = {"raw": raw}

    if reply and reply.get("thread_id"):
        message["threadId"] = reply["thread_id"]

    draft = service.users().drafts().create(
        userId="me",
        body={"message": message}
    ).execute()

    return {
        "id": draft.get("id"),
        "message_id": draft.get("message", {}).get("id"),
        "sender": sender,
    }
