
import pandas as pd
from datasets import load_dataset
from pathlib import Path


ML_DIR = Path(__file__).resolve().parent
OUTPUT_PATH = ML_DIR / "educationq_prepared.csv"


def main():
    print("Loading EducationQ dataset...")

    dataset = load_dataset(
        "SunriserFuture/EducationQ",
        "educationq_full"
    )

    data = dataset["train"].to_pandas()

    # Keep only questions with known difficulty labels
    data = data[data["difficulty"].notna()]
    data = data[data["difficulty"].str.strip() != ""]

    # Convert original difficulty symbols
    difficulty_mapping = {
        "+++++": "Hard",
        "++++": "Hard",
        "+++": "Hard",
        "++": "Medium",
        "+": "Medium",
        "-": "Medium",
        "--": "Medium",
        "---": "Easy",
        "----": "Easy",
        "-----": "Easy",
    }

    data["difficulty"] = data["difficulty"].map(
        difficulty_mapping
    )

    # Prepare columns expected by the ML model
    prepared_data = pd.DataFrame({
        "question_text": data["question"],
        "question_type": "MCQ",
        "marks": 1,
        "topic_name": data["category"],
        "difficulty": data["difficulty"]
    })

    prepared_data = prepared_data.dropna()

    # Save separately; do not overwrite existing dataset
    prepared_data.to_csv(OUTPUT_PATH, index=False)

    print("\nDataset prepared successfully!")
    print("Total questions:", len(prepared_data))

    print("\nDifficulty distribution:")
    print(prepared_data["difficulty"].value_counts())

    print("\nQuestion type distribution:")
    print(prepared_data["question_type"].value_counts())

    print("\nSaved to:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
