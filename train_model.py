
import pandas as pd
import re
import pickle
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Load dataset
df = pd.read_csv("data/emails_dataset.csv")

# Combine subject and body
df["text"] = df["subject"].fillna("") + " " + df["body"].fillna("")

# Clean text
def clean_text(text):
    text = text.lower()
    text = re.sub(r"http\S+|www\S+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

df["cleaned_text"] = df["text"].apply(clean_text)

X = df["cleaned_text"]
y = df["category"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# TF-IDF
vectorizer = TfidfVectorizer(
    max_features=10000,
    ngram_range=(1, 2)
)

X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

# Models
models = {
    "Naive Bayes": MultinomialNB(),
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Linear SVM": LinearSVC()
}

results = {}

for name, model in models.items():

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    model.fit(X_train_tfidf, y_train)

    predictions = model.predict(X_test_tfidf)

    accuracy = accuracy_score(y_test, predictions)

    results[name] = accuracy

    print("Accuracy:", round(accuracy * 100, 2), "%")

    print("\nClassification Report:")
    print(classification_report(y_test, predictions))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

# Compare models
print("\nMODEL COMPARISON")
print("-" * 40)

for name, accuracy in sorted(
    results.items(),
    key=lambda item: item[1],
    reverse=True
):
    print(name, ":", round(accuracy * 100, 2), "%")

# Save the best model from this split
best_name = max(results, key=results.get)
best_model = models[best_name]

MODELS_DIR = Path("backend") / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

with open(MODELS_DIR / "email_classifier.pkl", "wb") as file:
    pickle.dump(best_model, file)

with open(MODELS_DIR / "tfidf_vectorizer.pkl", "wb") as file:
    pickle.dump(vectorizer, file)

print("\nBest model saved:", best_name)
print("Model and vectorizer saved successfully.")
