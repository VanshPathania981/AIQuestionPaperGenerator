
import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parents[2]

if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.ml.predict import predict_difficulty


def test_question_variations():

    question_text = (
        "Explain how an operating system manages "
        "memory and processes."
    )

    topic_name = "Introduction to Computers"

    test_cases = [
        ("MCQ - 1 Mark", "MCQ", 1),
        ("MCQ - 2 Marks", "MCQ", 2),
        ("Short Answer - 3 Marks", "SHORT_ANSWER", 3),
        ("Long Answer - 5 Marks", "LONG_ANSWER", 5),
        ("Long Answer - 8 Marks", "LONG_ANSWER", 8),
    ]

    print("\n========== QUESTION VARIATION TEST ==========\n")

    for label, question_type, marks in test_cases:

        result = predict_difficulty(
            question_text=question_text,
            question_type=question_type,
            marks=marks,
            topic_name=topic_name,
            subject_name="Computer Science"
            )

        print(label)
        print("Predicted Difficulty:",
              result["predicted_difficulty"])
        print("Confidence:", result["confidence"], "%")
        print("----------------------------------------")


if __name__ == "__main__":
    test_question_variations()
