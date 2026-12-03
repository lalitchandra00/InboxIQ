
import pandas as pd
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC

from _paths import DATA_DIR

train_df = pd.read_csv(DATA_DIR / "emails_dataset.csv")
test_df = pd.read_csv(DATA_DIR / "unseen_test_emails.csv")


def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|www\S+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


train_text = (
    train_df["subject"].fillna("") + " " +
    train_df["body"].fillna("")
).apply(clean_text)

test_text = (
    test_df["subject"].fillna("") + " " +
    test_df["body"].fillna("")
).apply(clean_text)

vectorizer = TfidfVectorizer(
    max_features=10000,
    ngram_range=(1, 2)
)

X_train = vectorizer.fit_transform(train_text)
X_test = vectorizer.transform(test_text)

model = LinearSVC()
model.fit(X_train, train_df["category"])

predictions = model.predict(X_test)

test_df["predicted_category"] = predictions
test_df["correct"] = (
    test_df["category"] == test_df["predicted_category"]
)

errors = test_df[test_df["correct"] == False]

print("Total incorrect predictions:", len(errors))
print("\nMISCLASSIFIED EMAILS\n")

for _, row in errors.iterrows():
    print("-" * 70)
    print("Subject:", row["subject"])
    print("Actual:", row["category"])
    print("Predicted:", row["predicted_category"])
    print("Body:", row["body"])
