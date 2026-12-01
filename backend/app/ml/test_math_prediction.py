import joblib
import pandas as pd
from pathlib import Path

ML_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    ML_DIR / "models" / "mathematics_difficulty_model.pkl"
)

model = joblib.load(MODEL_PATH)

test_questions = [
    {
        "question_text": "What is the derivative of x squared?",
        "question_type": "Short Answer",
        "marks": 2,
        "topic_name": "Differentiation"
    },
    {
        "question_text": "Explain the fundamental theorem of calculus.",
        "question_type": "Long Answer",
        "marks": 5,
        "topic_name": "Integration"
    },
    {
        "question_text": "Prove a mathematical statement using mathematical induction.",
        "question_type": "Long Answer",
        "marks": 10,
        "topic_name": "Mathematical Induction"
    }
]

print("\n========== MATHEMATICS MODEL PREDICTIONS ==========")

for index, question in enumerate(test_questions, start=1):

    input_data = pd.DataFrame([question])

    prediction = model.predict(input_data)[0]

    probabilities = model.predict_proba(input_data)[0]

    confidence = max(probabilities) * 100

    print(f"\nQuestion {index}:")
    print("Text:", question["question_text"])
    print("Predicted Difficulty:", prediction)
    print("Confidence:", round(confidence, 2), "%")
    print("----------------------------------------")