
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from _paths import DATA_DIR

# Load datasets
train_data = pd.read_csv(DATA_DIR / "emails_dataset_final.csv")
test_data = pd.read_csv(DATA_DIR / "unseen_test_emails.csv")

# Combine subject and body
X_train = (
    train_data["subject"].fillna("") + " " +
    train_data["body"].fillna("")
)

y_train = train_data["category"]

X_test = (
    test_data["subject"].fillna("") + " " +
    test_data["body"].fillna("")
)

y_test = test_data["category"]

# Models
models = {
    "Naive Bayes": MultinomialNB(),
    "Logistic Regression": LogisticRegression(max_iter=2000),
    "Linear SVM": LinearSVC()
}

print("Training dataset:", train_data.shape)
print("Test dataset:", test_data.shape)
print("\nTraining category distribution:")
print(y_train.value_counts())

# Evaluate each model
for name, model in models.items():

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            strip_accents="unicode",
            ngram_range=(1, 2),
            max_features=15000,
            sublinear_tf=True
        )),
        ("classifier", model)
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    print("Accuracy:", round(accuracy_score(y_test, predictions) * 100, 2), "%")

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        labels=sorted(y_train.unique()),
        zero_division=0
    ))

    print("\nConfusion Matrix:")
    print(confusion_matrix(
        y_test,
        predictions,
        labels=sorted(y_train.unique())
    ))
