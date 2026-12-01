
import pandas as pd
from pathlib import Path

ML_DIR = Path(__file__).resolve().parent

DATASET_PATH = ML_DIR / "verified_questions_dataset.csv"
OUTPUT_PATH = ML_DIR / "mathematics_dataset.csv"


def prepare_math_dataset():

    if not DATASET_PATH.exists():
        print("Verified dataset not found.")
        return

    df = pd.read_csv(DATASET_PATH)

    # Select Mathematics questions
    math_df = df[
        df["subject"].astype(str).str.strip().str.lower()
        == "mathematics"
    ].copy()

    if math_df.empty:
        print("No Mathematics questions found.")
        return

    # Keep required columns
    required_columns = [
        "question_text",
        "question_type",
        "marks",
        "topic_name",
        "difficulty",
        "subject"
    ]

    math_df = math_df[required_columns]

    # Remove missing values
    math_df = math_df.dropna(
        subset=["question_text", "difficulty"]
    )

    # Normalize difficulty labels
    math_df["difficulty"] = (
        math_df["difficulty"]
        .astype(str)
        .str.strip()
        .str.capitalize()
    )

    # Save Mathematics dataset
    math_df.to_csv(OUTPUT_PATH, index=False)

    print("\nMATHEMATICS DATASET CREATED")
    print("--------------------------------")

    print("Total questions:", len(math_df))

    print("\nDifficulty distribution:")
    print(math_df["difficulty"].value_counts())

    print("\nSaved at:", OUTPUT_PATH)


if __name__ == "__main__":
    prepare_math_dataset()
