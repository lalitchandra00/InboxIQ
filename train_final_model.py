
import pandas as pd
import pickle
import os

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC

# Load dataset
data = pd.read_csv("data/emails_dataset_final.csv")

X = (
    data["subject"].fillna("") + " " +
    data["body"].fillna("")
)

y = data["category"]

# Create TF-IDF vectorizer
vectorizer = TfidfVectorizer(
    lowercase=True,
    strip_accents="unicode",
    ngram_range=(1, 2),
    max_features=15000,
    sublinear_tf=True
)

X_vectorized = vectorizer.fit_transform(X)

# Train Linear SVM
model = LinearSVC()
model.fit(X_vectorized, y)

# Create models directory
MODELS_DIR = os.path.join("backend", "models")
os.makedirs(MODELS_DIR, exist_ok=True)

# Save model
with open(os.path.join(MODELS_DIR, "email_classifier.pkl"), "wb") as file:
    pickle.dump(model, file)

# Save vectorizer
with open(os.path.join(MODELS_DIR, "tfidf_vectorizer.pkl"), "wb") as file:
    pickle.dump(vectorizer, file)

print("FINAL MODEL TRAINED SUCCESSFULLY")
print("----------------------------------")
print("Training emails:", len(data))
print("Categories:", model.classes_)
print("Features:", len(vectorizer.get_feature_names_out()))
print("Model saved:", os.path.join(MODELS_DIR, "email_classifier.pkl"))
print("Vectorizer saved:", os.path.join(MODELS_DIR, "tfidf_vectorizer.pkl"))
