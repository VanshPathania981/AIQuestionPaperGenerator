
import pandas as pd
from pathlib import Path

ML_DIR = Path(__file__).resolve().parent

DATASET_PATH = ML_DIR / "verified_questions_dataset.csv"


def main():

    print("\n========== VERIFIED DATASET VALIDATION ==========")

    df = pd.read_csv(DATASET_PATH)

    print("\nTotal questions:", len(df))

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate questions:")
    print(df["question_text"].duplicated().sum())

    print("\nInvalid marks:")
    print((df["marks"] <= 0).sum())

    print("\nSubject distribution:")
    print(df["subject"].value_counts())

    print("\nSubject vs Difficulty:")
    print(pd.crosstab(
        df["subject"],
        df["difficulty"]
    ))

    print("\nValidation completed!")


if __name__ == "__main__":
    main()
