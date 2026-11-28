
from gmail_integration.fetch_emails import fetch_emails
from gmail_integration.email_parser import parse_email
from src.predict import predict_email


def classify_gmail_emails(max_results=5):

    # Step 1: Fetch emails from Gmail
    raw_emails = fetch_emails(max_results=max_results)

    print(f"\nTotal emails fetched: {len(raw_emails)}")

    classified_emails = []

    # Step 2: Parse and classify each email
    for raw_email in raw_emails:

        parsed_email = parse_email(raw_email)

        # Extract subject and body
        subject = parsed_email["subject"]
        body = parsed_email["body"]

        try:
            # Step 3: Use existing ML model
            prediction = predict_email(subject, body)

            category = prediction["category"]

            # Combine parsed data and prediction
            email_result = {
                **parsed_email,
                "category": category
            }

            classified_emails.append(email_result)

            print("\n-----------------------------")
            print("Sender:", parsed_email["sender"])
            print("Subject:", subject)
            print("Predicted Category:", category)

        except Exception as error:
            print("Classification failed:", error)

    return classified_emails


if __name__ == "__main__":
    results = classify_gmail_emails(max_results=5)

    print("\n=============================")
    print("CLASSIFICATION SUMMARY")
    print("=============================")
    print("Successfully classified:", len(results))
