
import pandas as pd
from pathlib import Path

ML_DIR = Path(__file__).resolve().parent

ORIGINAL_PATH = ML_DIR / "questions_dataset.csv"
EDUCATIONQ_PATH = ML_DIR / "educationq_prepared.csv"
OUTPUT_PATH = ML_DIR / "combined_questions_dataset.csv"

REQUIRED_COLUMNS = [
    "question_text",
    "question_type",
    "marks",
    "topic_name",
    "difficulty"
]

# Mathematics topics
mathematics_keywords = [
    "relations and functions",
    "matrices",
    "determinants",
    "calculus",
    "probability",
    "vectors",
    "three dimensional geometry",
    "3d geometry",
    "linear programming",
    "inverse trigonometric functions",
    "continuity and differentiability",
    "application of derivatives",
    "integrals",
    "applications of integrals",
    "differential equations"
]


def identify_subject(topic):

    topic = str(topic).strip().lower()

    if any(keyword in topic for keyword in mathematics_keywords):
        return "Mathematics"

    return "Computer Science"


def main():

    print("Loading datasets...", flush=True)

    # Read datasets
    original = pd.read_csv(ORIGINAL_PATH)
    educationq = pd.read_csv(EDUCATIONQ_PATH)

    print("Both datasets loaded!", flush=True)

    # Validate required columns
    for column in REQUIRED_COLUMNS:

        if column not in original.columns:
            raise ValueError(
                f"Missing column in original dataset: {column}"
            )

        if column not in educationq.columns:
            raise ValueError(
                f"Missing column in EducationQ dataset: {column}"
            )

    # Keep required columns
    original = original[REQUIRED_COLUMNS].copy()
    educationq = educationq[REQUIRED_COLUMNS].copy()

    # Identify subjects in original dataset
    print("Identifying original subjects...", flush=True)

    original["subject"] = original["topic_name"].apply(
        identify_subject
    )

    print(original["subject"].value_counts())

    # EducationQ has mixed academic domains
    educationq["subject"] = "Unverified"

    print("Combining datasets...", flush=True)

    # Combine datasets
    combined = pd.concat(
        [original, educationq],
        ignore_index=True
    )

    # Clean question text
    combined["question_text"] = (
        combined["question_text"]
        .astype(str)
        .str.strip()
    )

    # Clean difficulty labels
    combined["difficulty"] = (
        combined["difficulty"]
        .astype(str)
        .str.strip()
        .str.capitalize()
    )

    # Clean question types
    combined["question_type"] = (
        combined["question_type"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    # Convert marks to numeric
    combined["marks"] = pd.to_numeric(
        combined["marks"],
        errors="coerce"
    )

    # Remove invalid rows
    combined = combined.dropna(
        subset=REQUIRED_COLUMNS
    )

    combined = combined[
        combined["difficulty"].isin(
            ["Easy", "Medium", "Hard"]
        )
    ]

    combined = combined[
        combined["marks"] > 0
    ]

    combined = combined[
        combined["question_text"] != ""
    ]

    # Remove duplicate questions
    combined = combined.drop_duplicates(
        subset=["question_text"],
        keep="first"
    )

    print("Data cleaning completed!", flush=True)

    # Save combined dataset
    combined.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("\nCombined dataset created successfully!")

    print("\nTotal questions:", len(combined))

    print("\nSubject distribution:")
    print(combined["subject"].value_counts())

    print("\nSubject vs Difficulty:")
    print(pd.crosstab(
        combined["subject"],
        combined["difficulty"]
    ))

    print("\nQuestion type distribution:")
    print(combined["question_type"].value_counts())

    print("\nSaved to:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
