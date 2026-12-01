
import pandas as pd
from pathlib import Path

print("VALIDATE DATASET FILE IS RUNNING")

ML_DIR = Path(__file__).resolve().parent

DATASET_PATH = ML_DIR / "combined_questions_dataset.csv"
ORIGINAL_PATH = ML_DIR / "questions_dataset.csv"


def main():

    # Check combined dataset
    if not DATASET_PATH.exists():
        print("Dataset file not found:", DATASET_PATH)
        return

    df = pd.read_csv(DATASET_PATH)

    print("\n========== DATASET VALIDATION ==========")

    print("\nTotal questions:", len(df))

    # Check missing values
    print("\nMissing values:")
    print(df.isnull().sum())

    # Check duplicate questions
    print("\nDuplicate question texts:")
    print(df["question_text"].duplicated().sum())

    # Check invalid marks
    print("\nInvalid marks:")
    print((df["marks"] <= 0).sum())

    # Check invalid difficulty labels
    print("\nInvalid difficulty labels:")

    valid_difficulties = ["Easy", "Medium", "Hard"]

    print(
        (~df["difficulty"].isin(valid_difficulties)).sum()
    )

    # Question type distribution
    print("\n========== QUESTION TYPE DISTRIBUTION ==========")
    print(df["question_type"].value_counts())

    # Marks distribution
    print("\n========== MARKS DISTRIBUTION ==========")
    print(df["marks"].value_counts().sort_index())

    # Question type vs marks
    print("\n========== QUESTION TYPE vs MARKS ==========")

    print(pd.crosstab(
        df["question_type"],
        df["marks"]
    ))

    # Difficulty distribution
    print("\n========== DIFFICULTY DISTRIBUTION ==========")
    print(df["difficulty"].value_counts())

    # Question type vs difficulty
    print("\n========== QUESTION TYPE vs DIFFICULTY ==========")

    print(pd.crosstab(
        df["question_type"],
        df["difficulty"]
    ))

    # Subject distribution
    print("\n========== SUBJECT DISTRIBUTION ==========")

    print(df["subject"].value_counts())

    # Subject vs difficulty
    print("\n========== SUBJECT vs DIFFICULTY ==========")

    print(pd.crosstab(
        df["subject"],
        df["difficulty"]
    ))

    # Unverified questions
    print("\nUnverified questions:")

    print(
        (df["subject"] == "Unverified").sum()
    )

    # Original dataset analysis
    if ORIGINAL_PATH.exists():

        original_df = pd.read_csv(ORIGINAL_PATH)

        print("\n========== ORIGINAL DATASET ANALYSIS ==========")

        print("\nTotal original questions:", len(original_df))

        print("\nQuestion Type Distribution:")
        print(original_df["question_type"].value_counts())

        print("\nDifficulty Distribution:")
        print(original_df["difficulty"].value_counts())

        print("\nQuestion Type vs Difficulty:")

        print(pd.crosstab(
            original_df["question_type"],
            original_df["difficulty"]
        ))

        print("\nMarks Distribution:")
        print(original_df["marks"].value_counts().sort_index())

        print("\nQuestion Type vs Marks:")

        print(pd.crosstab(
            original_df["question_type"],
            original_df["marks"]
        ))

    print("\nValidation completed!")


if __name__ == "__main__":
    main()
