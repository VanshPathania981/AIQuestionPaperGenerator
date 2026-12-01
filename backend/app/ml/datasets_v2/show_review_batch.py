
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent

df = pd.read_csv(BASE / "cs_candidates_to_review.csv")

# First batch: questions 1–10
batch = df.iloc[0:10]

for index, row in batch.iterrows():
    print("\n" + "=" * 70)
    print(f"QUESTION {index + 1}")
    print("=" * 70)
    print("Question:", row["question_text"])
    print("Current difficulty:", row["difficulty"])
    print("Question type:", row["question_type"])
    print("Marks:", row["marks"])
    print("Topic:", row["topic_name"])
