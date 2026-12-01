
import pandas as pd
from pathlib import Path

ML_DIR = Path(__file__).resolve().parent

INPUT_PATH = ML_DIR / "combined_questions_dataset.csv"
OUTPUT_PATH = ML_DIR / "verified_questions_dataset.csv"


def main():

    print("Preparing verified dataset...")

    if not INPUT_PATH.exists():
        print("Combined dataset not found:", INPUT_PATH)
        return

    df = pd.read_csv(INPUT_PATH)

    # Keep only verified subjects
    verified_df = df[
        df["subject"].isin([
            "Computer Science",
            "Mathematics"
        ])
    ].copy()

    # Keep required training columns
    verified_df = verified_df[
        [
            "question_text",
            "question_type",
            "marks",
            "topic_name",
            "difficulty",
            "subject"
        ]
    ]

    # Save separate verified dataset
    verified_df.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("\nVerified dataset created successfully!")

    print("\nTotal verified questions:", len(verified_df))

    print("\nSubject distribution:")
    print(verified_df["subject"].value_counts())

    print("\nSubject vs Difficulty:")
    print(pd.crosstab(
        verified_df["subject"],
        verified_df["difficulty"]
    ))

    print("\nSaved to:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
