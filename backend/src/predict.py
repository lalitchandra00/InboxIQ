import pickle

from pathlib import Path


MODELS_DIR = Path(__file__).resolve().parents[1] / "models"

with open(MODELS_DIR / "email_classifier.pkl", "rb") as file:
    model = pickle.load(file)

with open(MODELS_DIR / "tfidf_vectorizer.pkl", "rb") as file:
    vectorizer = pickle.load(file)


def predict_email(subject, body):
    subject = subject or ""
    body = body or ""

    if not subject.strip() and not body.strip():
        raise ValueError("Subject and body cannot both be empty.")

    text = subject + " " + body

    transformed_text = vectorizer.transform([text])
    prediction = model.predict(transformed_text)[0]

    return {"category": prediction}