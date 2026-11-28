
import pandas as pd
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# Load training dataset
train_df = pd.read_csv("C:\\Users\\DELL\\OneDrive\\Desktop\\Email_Classifier\\data\\emails_dataset (2).csv")

# Load independent test dataset
test_df = pd.read_csv("data/unseen_test_emails.csv")

# Prepare text
train_df["text"] = (
    train_df["subject"].fillna("") + " " +
    train_df["body"].fillna("")
)

test_df["text"] = (
    test_df["subject"].fillna("") + " " +
    test_df["body"].fillna("")
)

train_df["cleaned_text"] = train_df["text"].apply(clean_text)
test_df["cleaned_text"] = test_df["text"].apply(clean_text)

X_train = train_df["cleaned_text"]
y_train = train_df["category"]

X_test = test_df["cleaned_text"]
y_test = test_df["category"]

# Fit TF-IDF only on training data
vectorizer = TfidfVectorizer(
    max_features=10000,
    ngram_range=(1, 2)
)

X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

# Train Logistic Regression
model = LogisticRegression(max_iter=1000)
model.fit(X_train_tfidf, y_train)

# Predict unseen emails
predictions = model.predict(X_test_tfidf)

# Evaluation
print("\nAccuracy:", accuracy_score(y_test, predictions))

print("\nClassification Report:")
print(classification_report(y_test, predictions, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(
    y_test,
    predictions,
    labels=model.classes_
))

# Show incorrect predictions
results = test_df[["id", "subject", "category"]].copy()
results["predicted_category"] = predictions

incorrect = results[
    results["category"] != results["predicted_category"]
]

print("\nIncorrect Predictions:")
if incorrect.empty:
    print("No incorrect predictions.")
else:
    print(incorrect.to_string(index=False))
