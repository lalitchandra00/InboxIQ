
import base64
import re
import html

from datetime import datetime, timezone
from email.header import decode_header, make_header
from email.utils import parseaddr
from html.parser import HTMLParser


def decode_body(data):
    """Decode Gmail's Base64 URL-safe email content."""

    if not data:
        return ""

    decoded = base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))

    return decoded.decode("utf-8", errors="replace")


# Tags whose text content should never appear in the readable body.
SKIP_CONTENT_TAGS = {"script", "style", "head", "title", "noscript"}

# Tags that should break onto a new line in the readable body.
BLOCK_TAGS = {
    "address", "article", "aside", "blockquote", "dd", "div", "dl", "dt",
    "fieldset", "figcaption", "figure", "footer", "form", "h1", "h2", "h3",
    "h4", "h5", "h6", "header", "hr", "main", "nav", "ol", "p", "pre",
    "section", "table", "tbody", "td", "tfoot", "th", "thead", "tr", "ul",
}


class _HTMLTextExtractor(HTMLParser):
    """Convert HTML into readable plain text without CSS or scripts."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self._parts = []
        self._skip_depth = 0
        self._pre_depth = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()

        if tag in SKIP_CONTENT_TAGS:
            self._skip_depth += 1
            return

        if tag == "pre":
            self._pre_depth += 1
        elif tag == "br":
            self._parts.append("\n")
        elif tag == "li":
            self._parts.append("\n- ")
        elif tag == "img":
            alt = dict(attrs).get("alt")
            if alt:
                self._parts.append(" " + alt + " ")
        elif tag in BLOCK_TAGS:
            self._parts.append("\n")

    def handle_startendtag(self, tag, attrs):
        tag = tag.lower()

        if tag == "br":
            self._parts.append("\n")
        elif tag == "img":
            alt = dict(attrs).get("alt")
            if alt:
                self._parts.append(" " + alt + " ")
        elif tag in BLOCK_TAGS:
            self._parts.append("\n")

    def handle_endtag(self, tag):
        tag = tag.lower()

        if tag in SKIP_CONTENT_TAGS:
            if self._skip_depth:
                self._skip_depth -= 1
            return

        if tag == "pre" and self._pre_depth:
            self._pre_depth -= 1
        elif tag in BLOCK_TAGS:
            self._parts.append("\n")

    def handle_data(self, data):
        if self._skip_depth:
            return

        if self._pre_depth:
            self._parts.append(data)
        else:
            self._parts.append(re.sub(r"[ \t\r\f\v]+", " ", data))

    def get_text(self):
        return "".join(self._parts)


def html_to_text(value):
    """Turn an HTML string into clean, readable plain text."""

    if not value:
        return ""

    parser = _HTMLTextExtractor()
    parser.feed(value)
    parser.close()

    return clean_text(parser.get_text())


def clean_text(value):
    """Normalize whitespace and remove invisible characters."""

    if not value:
        return ""

    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = value.replace("\u00a0", " ").replace("\u200b", "").replace("\ufeff", "")
    value = re.sub(r"[ \t\f\v]+", " ", value)
    value = re.sub(r" *\n *", "\n", value)
    value = re.sub(r"\n{3,}", "\n\n", value)

    return value.strip()


def looks_like_html(value):
    """Return True when a text part actually contains HTML markup."""

    return bool(re.search(
        r"<\s*(html|body|div|p|br|table|style|span|a|ul|ol|li|tr|td)\b",
        value or "",
        flags=re.IGNORECASE,
    ))


def decode_header_value(value):
    """Decode RFC 2047 encoded headers such as emoji subjects."""

    if not value:
        return ""

    try:
        return str(make_header(decode_header(value)))
    except Exception:
        return value


def extract_body(payload):
    """Extract readable plain text from Gmail's nested MIME structure."""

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

    plain = "\n".join(plain_text).strip()
    html_body = "\n".join(html_text).strip()

    # Prefer a genuine plain-text part.
    if plain and not looks_like_html(plain):
        return clean_text(plain)

    # Otherwise convert HTML (this also drops <style> CSS and <script>).
    if html_body:
        return html_to_text(html_body)

    # Fallback: the plain part was actually markup.
    if plain:
        return html_to_text(plain)

    return ""


def parse_email(email_data):

    headers = email_data.get("payload", {}).get("headers", [])

    # Convert Gmail headers into a dictionary
    header_dict = {
        header["name"].lower(): header["value"]
        for header in headers
    }

    # Extract sender
    sender = parseaddr(decode_header_value(header_dict.get("from", "")))[1]

    # Extract subject
    subject = decode_header_value(header_dict.get("subject", ""))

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
