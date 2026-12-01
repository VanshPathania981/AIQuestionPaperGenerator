
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent

pairs = [
    (
        "Computer Science",
        "cs_candidates_to_review.csv",
        "cs_training_dataset_v2.csv"
    ),
    (
        "Mathematics",
        "math_candidates_to_review.csv",
        "math_training_dataset_v2.csv"
    )
]

def normalize(series):
    return (
        series.fillna("")
        .astype(str)
        .str.lower()
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

for name, candidate_file, existing_file in pairs:

    candidate = pd.read_csv(BASE / candidate_file)
    existing = pd.read_csv(BASE / existing_file)

    candidate_text = normalize(candidate["question_text"])
    existing_text = normalize(existing["question_text"])

    candidate_unique = set(candidate_text)
    existing_unique = set(existing_text)

    print("\n================================")
    print(name)
    print("================================")

    print("Candidate rows:", len(candidate))
    print("Duplicate candidates:",
          len(candidate) - len(candidate_unique))

    print("Duplicates with existing:",
          len(candidate_unique & existing_unique))

    print("Missing values:",
          int(candidate.isnull().sum().sum()))

    print("Difficulty distribution:")
    print(candidate["difficulty"].value_counts().to_dict())

    print("Question types:")
    print(candidate["question_type"].value_counts().to_dict())

    print("Invalid difficulties:",
          candidate[
              ~candidate["difficulty"].str.strip().str.capitalize()
              .isin(["Easy", "Medium", "Hard"])
          ].shape[0])

print("\nAUDIT COMPLETED")
