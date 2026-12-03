
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC

from _paths import DATA_DIR

# Load datasets
train_data = pd.read_csv(DATA_DIR / "emails_dataset_final.csv")
test_data = pd.read_csv(DATA_DIR / "unseen_test_emails.csv")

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

# Train Linear SVM
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        strip_accents="unicode",
        ngram_range=(1, 2),
        max_features=15000,
        sublinear_tf=True
    )),
    ("classifier", LinearSVC())
])

model.fit(X_train, y_train)

predictions = model.predict(X_test)

# Find incorrect predictions
results = test_data.copy()
results["predicted"] = predictions

errors = results[results["category"] != results["predicted"]]

print("Total incorrect predictions:", len(errors))

for _, row in errors.iterrows():
    print("\n" + "-" * 60)
    print("Subject:", row["subject"])
    print("Actual:", row["category"])
    print("Predicted:", row["predicted"])
    print("Body:", row["body"])
