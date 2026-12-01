
import pandas as pd
from pathlib import Path

ML_DIR = Path(__file__).resolve().parent
DATASET_PATH = ML_DIR / "mathematics_dataset.csv"

EXPECTED_COLUMNS = [
    "question_text",
    "question_type",
    "marks",
    "topic_name",
    "difficulty",
    "subject"
]


def validate_math_dataset():

    if not DATASET_PATH.exists():
        print("Mathematics dataset not found.")
        return

    df = pd.read_csv(DATASET_PATH)

    print("\n========== MATHEMATICS DATASET VALIDATION ==========")

    # 1. Check empty dataset
    if df.empty:
        print("ERROR: Dataset is empty.")
        return

    # 2. Check required columns
    missing_columns = [
        col for col in EXPECTED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        print("Missing columns:", missing_columns)
        return

    # 3. Check missing values
    print("\nMissing values:")
    print(df[EXPECTED_COLUMNS].isnull().sum())

    # 4. Check difficulty distribution
    print("\nDifficulty distribution:")
    print(df["difficulty"].value_counts())

    # 5. Check subject
    print("\nSubject distribution:")
    print(df["subject"].value_counts())

    # 6. Check invalid difficulty labels
    valid_difficulties = ["Easy", "Medium", "Hard"]

    invalid = df[
        ~df["difficulty"].isin(valid_difficulties)
    ]

    print("\nInvalid difficulty labels:", len(invalid))

    # 7. Check invalid marks
    df["marks"] = pd.to_numeric(
        df["marks"], errors="coerce"
    )

    invalid_marks = df[
        df["marks"].isna() | (df["marks"] <= 0)
    ]

    print("Invalid marks:", len(invalid_marks))

    # 8. Check duplicate questions
    duplicates = df.duplicated(
        subset=["question_text"]
    ).sum()

    print("Duplicate questions:", duplicates)

    print("\nTotal Mathematics questions:", len(df))

    print("\n====================================================")


if __name__ == "__main__":
    validate_math_dataset()
