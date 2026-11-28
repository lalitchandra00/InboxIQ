
import base64
import re
import html

from datetime import datetime, timezone
from email.utils import parseaddr


def decode_body(data):
    """Decode Gmail's Base64 URL-safe email content."""

    if not data:
        return ""

    decoded = base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))

    return decoded.decode("utf-8", errors="replace")


def extract_body(payload):
    """Extract plain text from Gmail's nested MIME structure."""

    plain_text = []
    html_text = []

    def process_parts(part):

        mime_type = part.get("mimeType", "")
        filename = part.get("filename", "")
        body_data = part.get("body", {}).get("data")

        # Ignore attachments
        if filename:
            return

        if mime_type == "text/plain" and body_data:
            plain_text.append(decode_body(body_data))

        elif mime_type == "text/html" and body_data:
            html_text.append(decode_body(body_data))

        for child in part.get("parts", []):
            process_parts(child)

    process_parts(payload)

    # Prefer plain text over HTML
    if plain_text:
        return "\n".join(plain_text).strip()

    if html_text:
        combined = "\n".join(html_text)
        combined = re.sub(r"<[^>]+>", " ", combined)
        return html.unescape(combined).strip()

    return ""


def parse_email(email_data):

    headers = email_data.get("payload", {}).get("headers", [])

    # Convert Gmail headers into a dictionary
    header_dict = {
        header["name"].lower(): header["value"]
        for header in headers
    }

    # Extract sender
    sender = parseaddr(header_dict.get("from", ""))[1]

    # Extract subject
    subject = header_dict.get("subject", "")

    # Extract email body
    body = extract_body(email_data.get("payload", {}))

    # Gmail internalDate is milliseconds since Unix epoch
    internal_date = email_data.get("internalDate")

    received_at = None

    if internal_date:
        received_at = datetime.fromtimestamp(
            int(internal_date) / 1000,
            tz=timezone.utc
        )

    return {
        "gmail_message_id": email_data.get("id"),
        "sender": sender,
        "subject": subject,
        "body": body,
        "received_at": received_at
    }
