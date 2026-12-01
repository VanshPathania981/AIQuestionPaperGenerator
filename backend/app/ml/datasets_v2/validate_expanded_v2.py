
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent

files = [
    "cs_expanded_provisional_v2.csv",
    "math_expanded_provisional_v2.csv"
]

for filename in files:

    df = pd.read_csv(BASE / filename)

    print("\n================================")
    print(filename)
    print("================================")

    print("Total rows:", len(df))
    print("Missing values:", int(df.isnull().sum().sum()))

    print("\nSubject distribution:")
    print(df["subject"].value_counts().to_dict())

    print("\nDifficulty distribution:")
    print(df["difficulty"].value_counts().to_dict())

    marks = pd.to_numeric(df["marks"], errors="coerce")

    print("\nInvalid marks:", int(
        (marks.isna() | (marks <= 0)).sum()
    ))

    print("Empty questions:", int(
        df["question_text"].fillna("").str.strip().eq("").sum()
    ))

    print("Duplicate questions:", int(
        df["question_text"].str.strip().str.lower().duplicated().sum()
    ))

print("\nVALIDATION COMPLETED")
