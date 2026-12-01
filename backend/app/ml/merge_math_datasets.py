
import pandas as pd
from pathlib import Path

ML_DIR = Path(__file__).resolve().parent

ORIGINAL_PATH = ML_DIR / "mathematics_dataset.csv"
HARD_PATH = ML_DIR / "hard_math_questions.csv"

OUTPUT_PATH = ML_DIR / "mathematics_dataset_reviewed.csv"


def merge_datasets():

    if not ORIGINAL_PATH.exists():
        print("Original Mathematics dataset not found.")
        return

    if not HARD_PATH.exists():
        print("Hard Mathematics questions file not found.")
        return

    original = pd.read_csv(ORIGINAL_PATH)
    hard = pd.read_csv(HARD_PATH)

    required_columns = [
        "question_text",
        "question_type",
        "marks",
        "topic_name",
        "difficulty",
        "subject"
    ]

    for column in required_columns:
        if column not in original.columns or column not in hard.columns:
            print("Missing column:", column)
            return

    # Confirm candidate questions are labelled Hard
    hard["difficulty"] = (
        hard["difficulty"].astype(str).str.strip().str.capitalize()
    )

    hard["subject"] = (
        hard["subject"].astype(str).str.strip()
    )

    if not (hard["difficulty"] == "Hard").all():
        print("Error: All additional questions must be labelled Hard.")
        return

    if not (hard["subject"].str.lower() == "mathematics").all():
        print("Error: All additional questions must be Mathematics.")
        return

    # Combine datasets
    combined = pd.concat(
        [original[required_columns], hard[required_columns]],
        ignore_index=True
    )

    # Remove duplicate questions
    combined["question_text"] = (
        combined["question_text"].astype(str).str.strip()
    )

    combined = combined.drop_duplicates(
        subset=["question_text"]
    )

    # Save separate combined dataset
    combined.to_csv(OUTPUT_PATH, index=False)

    print("\nMATHEMATICS DATASETS MERGED")
    print("--------------------------------")
    print("Original questions:", len(original))
    print("Additional questions:", len(hard))
    print("Final questions:", len(combined))

    print("\nDifficulty distribution:")
    print(combined["difficulty"].value_counts())

    print("\nSaved at:", OUTPUT_PATH)


if __name__ == "__main__":
    merge_datasets()
