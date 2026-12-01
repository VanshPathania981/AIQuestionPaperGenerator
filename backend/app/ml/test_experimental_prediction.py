
import joblib
import pandas as pd

from pathlib import Path

ML_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    ML_DIR / "models" / "difficulty_model_experimental.pkl"
)


def test_predictions():

    if not MODEL_PATH.exists():
        print("Experimental model not found.")
        return

    model = joblib.load(MODEL_PATH)

    test_questions = [
        {
            "question_text": "What is a computer?",
            "question_type": "MCQ",
            "marks": 1,
            "topic_name": "Introduction to Computers"
        },
        {
            "question_text": "Explain the working of a binary search algorithm with an example.",
            "question_type": "SHORT_ANSWER",
            "marks": 3,
            "topic_name": "Algorithms"
        },
        {
            "question_text": "Analyze the time complexity of merge sort and compare it with quick sort.",
            "question_type": "LONG_ANSWER",
            "marks": 5,
            "topic_name": "Algorithms"
        },
        {
            "question_text": "Explain the concept of an operating system and its major functions.",
            "question_type": "SHORT_ANSWER",
            "marks": 3,
            "topic_name": "Operating Systems"
        },
        {
            "question_text": "Design an efficient algorithm to detect cycles in a directed graph and analyze its complexity.",
            "question_type": "LONG_ANSWER",
            "marks": 8,
            "topic_name": "Data Structures"
        }
    ]

    print("\n========== EXPERIMENTAL MODEL PREDICTIONS ==========")

    for index, question in enumerate(test_questions, start=1):

        input_data = pd.DataFrame([question])

        prediction = model.predict(input_data)[0]

        probabilities = model.predict_proba(input_data)[0]

        confidence = max(probabilities) * 100

        print(f"\nQuestion {index}:")
        print("Text:", question["question_text"])
        print("Type:", question["question_type"])
        print("Marks:", question["marks"])
        print("Predicted Difficulty:", prediction)
        print("Confidence:", round(confidence, 2), "%")

        print("\nClass probabilities:")

        for label, probability in zip(
            model.classes_,
            probabilities
        ):
            print(f"{label}: {probability * 100:.2f}%")

        print("----------------------------------------")


if __name__ == "__main__":
    test_predictions()
