
import _paths  # noqa: F401

from src.predict import predict_email

emails = [
    {
        "subject": "Your semester examination timetable",
        "body": "The university has published the examination schedule for all students."
    },
    {
        "subject": "Python developer internship",
        "body": "We are hiring interns with Python programming skills."
    },
    {
        "subject": "Your login verification code",
        "body": "Use this one-time password to verify your account."
    },
    {
        "subject": "Birthday party invitation",
        "body": "Join us this Saturday to celebrate my birthday."
    },
    {
        "subject": "Electricity bill generated",
        "body": "Your monthly electricity bill is ready for payment."
    }
]

for email in emails:
    result = predict_email(email["subject"], email["body"])

    print("\nSubject:", email["subject"])
    print("Predicted category:", result["category"])
