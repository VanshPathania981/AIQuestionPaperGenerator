
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

FILES = [
    "verified_questions_dataset.csv",
    "mathematics_dataset_reviewed.csv"
]

for filename in FILES:
    path = BASE_DIR / filename

    print("\n" + "=" * 50)
    print("DATASET:", filename)
    print("=" * 50)

    if not path.exists():
        print("FILE NOT FOUND:", path)
        continue

    df = pd.read_csv(path)

    print("Total questions:", len(df))
    print("\nColumns:")
    print(df.columns.tolist())

    if "difficulty" in df.columns:
        print("\nDifficulty distribution:")
        print(df["difficulty"].value_counts(dropna=False))

    if "subject" in df.columns:
        print("\nSubject distribution:")
        print(df["subject"].value_counts(dropna=False))

    if "question_type" in df.columns:
        print("\nQuestion type distribution:")
        print(df["question_type"].value_counts(dropna=False))

    if "question_text" in df.columns:
        print("\nMissing question text:", df["question_text"].isna().sum())
        print("Duplicate questions:", df["question_text"].duplicated().sum())

    print("\nMissing values:")
    print(df.isnull().sum())
