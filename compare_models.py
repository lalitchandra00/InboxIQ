
import pandas as pd
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

from sklearn.metrics import accuracy_score, f1_score, classification_report


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# Load datasets
train_df = pd.read_csv("C:\\Users\\DELL\\OneDrive\\Desktop\\Email_Classifier\\data\\emails_dataset (2).csv")
test_df = pd.read_csv("C:\\Users\\DELL\\OneDrive\\Desktop\\Email_Classifier\\data\\unseen_test_emails.csv")

# Prepare text
train_df["text"] = (
    train_df["subject"].fillna("") + " " +
    train_df["body"].fillna("")
)

test_df["text"] = (
    test_df["subject"].fillna("") + " " +
    test_df["body"].fillna("")
)

X_train = train_df["text"].apply(clean_text)
y_train = train_df["category"]

X_test = test_df["text"].apply(clean_text)
y_test = test_df["category"]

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

# Compare models
for name, model in models.items():

    model.fit(X_train_tfidf, y_train)

    predictions = model.predict(X_test_tfidf)

    accuracy = accuracy_score(y_test, predictions)
    f1 = f1_score(y_test, predictions, average="macro")

    print("\n" + "=" * 45)
    print(name)
    print("=" * 45)

    print("Accuracy:", round(accuracy * 100, 2), "%")
    print("Macro F1-score:", round(f1 * 100, 2), "%")

    print("\nClassification Report:")
    print(classification_report(y_test, predictions, zero_division=0))
