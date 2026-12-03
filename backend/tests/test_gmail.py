
from gmail_integration.fetch_emails import fetch_emails

emails = fetch_emails(max_results=5)

print(f"Total emails fetched: {len(emails)}")

for email in emails:
    print("Email ID:", email["id"])
