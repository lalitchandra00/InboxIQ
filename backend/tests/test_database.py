
from database.repository import (
    save_email,
    get_email,
    get_all_emails,
    update_category,
    delete_email
)


# 1. Insert an email
email_id = save_email(
    gmail_message_id="test_001",
    sender="hr@example.com",
    subject="Python Developer Internship",
    body="We are hiring Python developer interns.",
    category="Job/Internship"
)

print("Inserted ID:", email_id)


# 2. Retrieve one email
email = get_email("test_001")

if email:
    print("\nEmail found!")
    print("Sender:", email.sender)
    print("Subject:", email.subject)
    print("Category:", email.category)


# 3. Retrieve all emails
emails = get_all_emails()

print("\nTotal emails:", len(emails))


# 4. Update category
update_category("test_001", "Others")


# 5. Verify duplicate prevention
save_email(
    gmail_message_id="test_001",
    sender="hr@example.com",
    subject="Python Developer Internship",
    body="We are hiring Python developer interns.",
    category="Job/Internship"
)


# 6. Delete test email
delete_email("test_001")
