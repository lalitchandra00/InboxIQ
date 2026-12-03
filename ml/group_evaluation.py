
import pandas as pd
import re

from sklearn.model_selection import GroupShuffleSplit
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

from sklearn.metrics import accuracy_score, classification_report

from _paths import DATA_DIR

# Load dataset
df = pd.read_csv(DATA_DIR / "emails_dataset.csv")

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

# Identify scenario groups using repeated subjects
df["group"] = df.groupby(["category", "subject"]).ngroup()

X = df["cleaned_text"]
y = df["category"]
groups = df["group"]

# Split by scenario group
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42
)

train_index, test_index = next(
    splitter.split(X, y, groups)
)

X_train = X.iloc[train_index]
X_test = X.iloc[test_index]

y_train = y.iloc[train_index]
y_test = y.iloc[test_index]

print("Training emails:", len(X_train))
print("Testing emails:", len(X_test))

# Verify no group overlap
train_groups = set(groups.iloc[train_index])
test_groups = set(groups.iloc[test_index])

print("Overlapping groups:", len(train_groups & test_groups))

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

# Train and evaluate
for name, model in models.items():

    print("\n" + "=" * 55)
    print(name)
    print("=" * 55)

    model.fit(X_train_tfidf, y_train)

    predictions = model.predict(X_test_tfidf)

    print(
        "Accuracy:",
        round(accuracy_score(y_test, predictions) * 100, 2),
        "%"
    )

    print("\nClassification Report:")
    print(classification_report(y_test, predictions))
