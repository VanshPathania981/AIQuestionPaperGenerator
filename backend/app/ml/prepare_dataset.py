
import pandas as pd
from pathlib import Path

from sqlalchemy.orm import Session

from app.database.connection import SessionLocal
from app.database.models import Question, Topic

def prepare_dataset():

    db: Session = SessionLocal()

    try:
        questions = (
            db.query(Question, Topic)
            .join(Topic, Question.topic_id == Topic.id)
            .all()
        )

        dataset = []

        for question, topic in questions:

            if not question.difficulty:
                continue

            difficulty = question.difficulty.strip().lower()

            if difficulty not in ["easy", "medium", "hard"]:
                continue

            dataset.append({
                "question_text": question.question_text,
                "question_type": question.question_type or "UNKNOWN",
                "marks": question.marks or 1.0,
                "topic_name": topic.name,
                "difficulty": difficulty
            })

        if not dataset:
            print("No labelled questions found!")
            return

        df = pd.DataFrame(dataset)

        output_path = Path(__file__).resolve().parent / "questions_dataset.csv"

        df.to_csv(output_path, index=False)

        print("Dataset created successfully!")
        print("Total labelled questions:", len(df))
        print("\nDifficulty distribution:")
        print(df["difficulty"].value_counts())
        print("\nSaved to:", output_path)

    finally:
        db.close()

if __name__ == "__main__":
    prepare_dataset()