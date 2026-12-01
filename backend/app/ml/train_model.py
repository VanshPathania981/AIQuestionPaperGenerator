
import pandas as pd
import joblib
import json

from pathlib import Path
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    accuracy_score,
    confusion_matrix
)

ML_DIR = Path(__file__).resolve().parent

# Use only the verified dataset
DATASET_PATH = ML_DIR / "verified_questions_dataset.csv"

MODEL_DIR = ML_DIR / "models"

EXPECTED_CLASSES = ["Easy", "Medium", "Hard"]


def train_model():

    # 1. Check dataset
    if not DATASET_PATH.exists():
        print("Verified dataset not found:", DATASET_PATH)
        return

    df = pd.read_csv(DATASET_PATH)

    if df.empty:
        print("Dataset is empty.")
        return

    required_columns = [
        "question_text",
        "question_type",
        "marks",
        "topic_name",
        "difficulty",
        "subject"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        print("Missing columns:", missing_columns)
        return

    # 2. Use only Computer Science questions
    df = df[
    df["subject"]
    .astype(str)
    .str.strip()
    .str.lower()
    == "computer science"
    ].copy()
    print("\nComputer Science questions:", len(df))

    # 3. Clean dataset
    df = df.dropna(
        subset=["question_text", "difficulty"]
    ).copy()

    df["question_text"] = (
        df["question_text"]
        .astype(str)
        .str.strip()
    )
    df = df.drop_duplicates(
    subset=["question_text"],
    keep="first"
    ).copy()
    df["question_type"] = (
        df["question_type"]
        .fillna("UNKNOWN")
        .astype(str)
    )

    df["topic_name"] = (
        df["topic_name"]
        .fillna("UNKNOWN")
        .astype(str)
    )

    df["marks"] = pd.to_numeric(
        df["marks"],
        errors="coerce"
    )

    df = df.dropna(subset=["marks"])
    df = df[df["marks"] > 0]

    df["difficulty"] = (
        df["difficulty"]
        .astype(str)
        .str.strip()
        .str.capitalize()
    )

    df = df[
        df["difficulty"].isin(EXPECTED_CLASSES)
    ]

    if df.empty:
        print("No valid training records.")
        return

    # 4. Check class distribution
    class_counts = df["difficulty"].value_counts()

    print("\nDifficulty distribution:")
    print(class_counts)

    if len(class_counts) != 3:
        print("All three difficulty classes are required.")
        return

    if class_counts.min() < 2:
        print("Each class needs at least 2 examples.")
        return

    X = df[
        [
            "question_text",
            "question_type",
            "marks",
            "topic_name"
        ]
    ]

    y = df["difficulty"]

    # 5. Split dataset
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    print("\nTraining questions:", len(X_train))
    print("Testing questions:", len(X_test))

    # 6. Preprocessing
    preprocessing = ColumnTransformer(
        transformers=[
            (
                "text",
                TfidfVectorizer(
                    max_features=3000,
                    ngram_range=(1, 2)
                ),
                "question_text"bg
            ),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                ["question_type", "topic_name"]
            ),
            (
                "numeric",
                StandardScaler(),
                ["marks"]
            )
        ]
    )

    # 7. Build model
    model = Pipeline([
        ("preprocessing", preprocessing),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    # 8. Train and evaluate
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    macro_f1 = f1_score(
    y_test,
    predictions,
    labels=EXPECTED_CLASSES,
    average="macro",
    zero_division=0
    )
    macro_f1 = f1_score(
    y_test,
    predictions,
    labels=EXPECTED_CLASSES,
    average="macro",
    zero_division=0
)
    print("Macro F1:", round(macro_f1, 4))
    accuracy = accuracy_score(
        y_test,
        predictions
    )


    report = classification_report(
        y_test,
        predictions,
        labels=EXPECTED_CLASSES,
        zero_division=0,
        output_dict=True
    )

    print(
        "\nExperimental Model Accuracy:",
        round(accuracy * 100, 2),
        "%"
    )

    print("\nClassification Report:")

    print(classification_report(
        y_test,
        predictions,
        labels=EXPECTED_CLASSES,
        zero_division=0
    ))

    print("\nConfusion Matrix:")

    print(confusion_matrix(
        y_test,
        predictions,
        labels=EXPECTED_CLASSES
    ))

    # 9. Retrain using all verified CS questions
    model.fit(X, y)

    # 10. Save as a separate experimental model
    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    model_path = (
        MODEL_DIR / "difficulty_model_experimental.pkl"
    )

    joblib.dump(model, model_path)

    # 11. Save evaluation metrics
    metrics = {
        "model_type": "Experimental Computer Science",
        "accuracy": float(accuracy),
        "classification_report": report,
         "macro_f1": float(macro_f1),
        "dataset_size": int(len(df)),
        "training_size": int(len(X_train)),
        "testing_size": int(len(X_test)),
        "class_distribution": {
            str(key): int(value)
            for key, value in class_counts.items()
        }
    }
    
    metrics_path = (
        MODEL_DIR / "experimental_training_metrics.json"
    )

    with open(
        metrics_path,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(metrics, file, indent=4)

    print("\nExperimental model trained successfully!")
    print("Model:", model_path)
    print("Metrics:", metrics_path)


if __name__ == "__main__":

    print("\n================================")
    print("EXPERIMENTAL AI DIFFICULTY MODEL")
    print("================================\n")

    train_model()

    print("\n================================")
    print("TRAINING PROCESS COMPLETED")
    print("================================")
