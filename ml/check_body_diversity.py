import pandas as pd

from _paths import DATA_DIR

df = pd.read_csv(DATA_DIR / "emails_dataset.csv")

repeated_subjects = (
    df["subject"]
    .value_counts()
    .loc[lambda x: x >= 5]
    .index
)

for subject in repeated_subjects:
    group = df[df["subject"] == subject]

    print("\n" + "=" * 90)
    print("SUBJECT:", subject)
    print("TOTAL EMAILS:", len(group))
    print("UNIQUE BODIES:", group["body"].nunique())

    for body in group["body"].drop_duplicates().head(3):
        print("\nBODY:", body[:350])
