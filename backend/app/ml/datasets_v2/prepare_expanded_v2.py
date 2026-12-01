
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent

configs = [
    {
        "name": "Computer Science",
        "existing": "cs_training_dataset_v2.csv",
        "candidates": "cs_candidates_to_review.csv",
        "output": "cs_expanded_provisional_v2.csv",
        "subject": "Computer Science"
    },
    {
        "name": "Mathematics",
        "existing": "math_training_dataset_v2.csv",
        "candidates": "math_candidates_to_review.csv",
        "output": "math_expanded_provisional_v2.csv",
        "subject": "Mathematics"
    }
]

required = [
    "question_text",
    "question_type",
    "marks",
    "topic_name",
    "difficulty",
    "subject"
]

for config in configs:
    old = pd.read_csv(BASE / config["existing"])
    new = pd.read_csv(BASE / config["candidates"])

    old = old[required].copy()
    new = new[required].copy()

    combined = pd.concat([old, new], ignore_index=True)

    combined["question_text"] = (
        combined["question_text"].fillna("").astype(str).str.strip()
    )

    combined["subject"] = config["subject"]

    combined = combined[
        combined["question_text"] != ""
    ]

    combined = combined.drop_duplicates(
        subset=["question_text"],
        keep="first"
    )

    combined["marks"] = pd.to_numeric(
        combined["marks"], errors="coerce"
    )

    combined = combined.dropna(subset=["marks"])

    combined.to_csv(
        BASE / config["output"],
        index=False
    )

    print("\n", config["name"])
    print("Expanded rows:", len(combined))
    print("Difficulty:", combined["difficulty"].value_counts().to_dict())
    print("Saved:", config["output"])

print("\nPreparation completed.")
