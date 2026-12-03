
import pandas as pd

from _paths import DATA_DIR

df = pd.read_csv(DATA_DIR / "emails_dataset.csv")

subject_groups = df.groupby("subject").agg(
    count=("category", "size"),
    categories=("category", "nunique"),
    labels=("category", lambda x: ", ".join(sorted(x.unique())))
)

repeated = subject_groups[
    subject_groups["count"] > 1
].sort_values("count", ascending=False)

print("\nREPEATED SUBJECT ANALYSIS")
print(repeated.to_string())

print("\nSUBJECTS WITH DIFFERENT CATEGORY LABELS")
print(
    repeated[repeated["categories"] > 1].to_string()
)
