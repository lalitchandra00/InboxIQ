
import pandas as pd

# Load dataset
df = pd.read_csv("C:\\Users\\DELL\\OneDrive\\Desktop\\Email_Classifier\\data\\emails_dataset.csv")

# Check category distribution
print("\nCATEGORY DISTRIBUTION")
print(df["category"].value_counts())

# Check missing values
print("\nMISSING VALUES")
print(df.isnull().sum())

# Check exact duplicate emails
df["combined_text"] = (
    df["subject"].fillna("").str.lower().str.strip()
    + " "
    + df["body"].fillna("").str.lower().str.strip()
)

duplicates = df[df.duplicated(subset="combined_text", keep=False)]

print("\nEXACT DUPLICATE EMAILS")
print("Total duplicate rows:", len(duplicates))

if not duplicates.empty:
    print(duplicates[["subject", "category"]].to_string(index=False))

# Check duplicate subjects
print("\nREPEATED SUBJECTS")
print(df["subject"].value_counts().head(20))

# Check dataset dimensions
print("\nDATASET SHAPE:", df.shape)
