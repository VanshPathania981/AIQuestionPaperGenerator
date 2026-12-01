
import joblib
import pandas as pd

from pathlib import Path

ML_DIR = Path(__file__).resolve().parent
MODEL_DIR = ML_DIR / "models"

# Model paths
CS_MODEL_PATH = MODEL_DIR / "difficulty_model_experimental.pkl"
MATH_MODEL_PATH = MODEL_DIR / "mathematics_difficulty_model.pkl"

# Load models once
CS_MODEL = (
    joblib.load(CS_MODEL_PATH)
    if CS_MODEL_PATH.exists()
    else None
)

MATH_MODEL = (
    joblib.load(MATH_MODEL_PATH)
    if MATH_MODEL_PATH.exists()
    else None
)


def predict_difficulty(
    question_text,
    question_type,
    marks,
    topic_name,
    subject_name
):

    subject = str(subject_name).strip().lower()

    # Select model
    if subject in [
        "computer science",
        "dsa",
        "data structures",
        "data structures and algorithms"
    ]:
        model = CS_MODEL
        model_type = "TF-IDF + Logistic Regression"

    elif subject in ["mathematics", "math", "maths"]:
        model = MATH_MODEL
        model_type = "TF-IDF + Logistic Regression"

    else:
        raise ValueError(
            f"AI difficulty prediction is not supported for {subject_name}."
        )

    if model is None:
        raise FileNotFoundError(
            f"Trained model not found for {subject_name}."
        )

    # Validate input
    if not question_text or not str(question_text).strip():
        raise ValueError("Question text cannot be empty.")

    if marks is None or float(marks) <= 0:
        raise ValueError("Marks must be greater than zero.")

    # Prepare input
    input_data = pd.DataFrame([{
        "question_text": str(question_text).strip(),
        "question_type": question_type,
        "marks": float(marks),
        "topic_name": topic_name
    }])

    # Predict
    prediction = model.predict(input_data)[0]

    probabilities = model.predict_proba(input_data)[0]
    confidence = float(max(probabilities))

    return {
        "predicted_difficulty": str(prediction),
        "confidence": round(confidence * 100, 2),
        "model_type": model_type,
        "subject": subject_name,
        "low_confidence": confidence < 0.50
    }
