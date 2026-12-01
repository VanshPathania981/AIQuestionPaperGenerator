
import pandas as pd
from pathlib import Path

ML_DIR = Path(__file__).resolve().parent

DATASET_PATH = ML_DIR / "mathematics_dataset_reviewed.csv"

EXPECTED_COLUMNS = [
    "question_text",
    "question_type",
    "marks",
    "topic_name",
    "difficulty",
    "subject"
]


def validate_dataset():

    if not DATASET_PATH.exists():
        print("Combined Mathematics dataset not found.")
        return

    df = pd.read_csv(DATASET_PATH)

    print("\n========== MATHEMATICS DATASET VALIDATION ==========")

    if df.empty:
        print("ERROR: Dataset is empty.")
        return

    # Check required columns
    missing_columns = [
        col for col in EXPECTED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        print("Missing columns:", missing_columns)
        return

    # Check missing values
    print("\nMissing values:")
    print(df[EXPECTED_COLUMNS].isnull().sum())

    # Check subject
    print("\nSubject distribution:")
    print(df["subject"].value_counts())

    # Check difficulty
    print("\nDifficulty distribution:")
    print(df["difficulty"].value_counts())

    # Check invalid difficulty
    valid_labels = ["Easy", "Medium", "Hard"]

    invalid_labels = df[
        ~df["difficulty"].isin(valid_labels)
    ]

    print("\nInvalid difficulty labels:", len(invalid_labels))

    # Check marks
    df["marks"] = pd.to_numeric(
        df["marks"], errors="coerce"
    )

    invalid_marks = df[
        df["marks"].isna() | (df["marks"] <= 0)
    ]

    print("Invalid marks:", len(invalid_marks))

    # Check duplicate questions
    duplicates = df.duplicated(
        subset=["question_text"]
    ).sum()

    print("Duplicate questions:", duplicates)

    print("\nTotal questions:", len(df))

    print("\n====================================================")


if __name__ == "__main__":
    validate_dataset()
