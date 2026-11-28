
import pandas as pd
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

df = pd.read_csv("C:\\Users\\DELL\\OneDrive\\Desktop\\Email_Classifier\\data\\emails_dataset (2).csv")

def clean_text(text):
    text = text.lower()
    text = re.sub(r"http\S+|www\S+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

df["text"] = (df["subject"] + " " + df["body"]).apply(clean_text)

vectorizer = TfidfVectorizer(
    max_features=10000,
    ngram_range=(1, 2)
)

X = vectorizer.fit_transform(df["text"])
y = df["category"]

model = LogisticRegression(max_iter=1000)
model.fit(X, y)

test_emails = [
    {
        "subject": "Your one-time verification code",
        "body": "Enter 729184 to confirm your identity and access your account.",
        "expected": "Authentication"
    },
    {
        "subject": "Invitation to technical interview",
        "body": "Our recruitment team would like to schedule your interview for the Python developer position.",
        "expected": "Job/Internship"
    },
    {
        "subject": "Library books must be returned",
        "body": "Students are requested to return borrowed books before the semester examination.",
        "expected": "Education"
    },
    {
        "subject": "Are you joining us this weekend?",
        "body": "We are planning a get-together on Sunday. Let us know if you can come.",
        "expected": "Social"
    },
    {
        "subject": "Your monthly electricity statement",
        "body": "Your latest electricity consumption statement is available. Please review the amount due.",
        "expected": "Others"
    }
]

for email in test_emails:
    text = clean_text(email["subject"] + " " + email["body"])
    vector = vectorizer.transform([text])

    prediction = model.predict(vector)[0]
    probabilities = model.predict_proba(vector)[0]
    confidence = max(probabilities)

    print("\nSubject:", email["subject"])
    print("Expected:", email["expected"])
    print("Predicted:", prediction)
    print("Confidence:", round(confidence * 100, 2), "%")
