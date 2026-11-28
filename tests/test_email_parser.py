
from gmail_integration.fetch_emails import fetch_emails
from gmail_integration.email_parser import parse_email


emails = fetch_emails(max_results=5)

print("Total emails fetched:", len(emails))

for raw_email in emails:

    parsed_email = parse_email(raw_email)

    print("\n-----------------------------")
    print("Gmail ID:", parsed_email["gmail_message_id"])
    print("Sender:", parsed_email["sender"])
    print("Subject:", parsed_email["subject"])
    print("Received:", parsed_email["received_at"])
    print("Body length:", len(parsed_email["body"]))
