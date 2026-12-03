
from gmail_integration.fetch_emails import fetch_emails
from gmail_integration.email_parser import parse_email

from src.predict import predict_email

from database.repository import save_email


def process_emails(max_results=10):

    # STEP 1: Fetch emails from Gmail
    raw_emails = fetch_emails(max_results=max_results)

    print(f"\nTotal emails fetched: {len(raw_emails)}")

    saved_count = 0
    skipped_count = 0
    failed_count = 0

    # STEP 2: Process each email
    for raw_email in raw_emails:

        try:
            # Parse Gmail response
            parsed_email = parse_email(raw_email)

            subject = parsed_email["subject"]
            body = parsed_email["body"]

            # STEP 3: Classify email
            prediction = predict_email(subject, body)

            category = prediction["category"]

            # STEP 4: Save in PostgreSQL
            email_id = save_email(
                gmail_message_id=parsed_email["gmail_message_id"],
                sender=parsed_email["sender"],
                subject=subject,
                body=body,
                category=category,
                received_at=parsed_email["received_at"]
            )

            if email_id is not None:
                saved_count += 1

                print("\n-----------------------------")
                print("Sender:", parsed_email["sender"])
                print("Subject:", subject)
                print("Category:", category)
                print("Database ID:", email_id)

            else:
                skipped_count += 1

        except Exception as error:

            failed_count += 1
            print("Email processing failed:", error)

    # STEP 5: Display summary
    print("\n========== PIPELINE SUMMARY ==========")
    print("Fetched:", len(raw_emails))
    print("Saved:", saved_count)
    print("Skipped (duplicates):", skipped_count)
    print("Failed:", failed_count)
    print("======================================")


if __name__ == "__main__":
    process_emails(max_results=5)
