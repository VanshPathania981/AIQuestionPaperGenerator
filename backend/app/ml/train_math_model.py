
import json
import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    classification_report,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)


ML_DIR = Path(__file__).resolve().parent

DATASET_PATH = ML_DIR / "mathematics_dataset_reviewed.csv"

MODEL_DIR = ML_DIR / "models"

MODEL_PATH = MODEL_DIR / "mathematics_difficulty_model.pkl"

METRICS_PATH = MODEL_DIR / "mathematics_training_metrics.json"


def train_math_model():

    if not DATASET_PATH.exists():
        print("Mathematics dataset not found.")
        return

    df = pd.read_csv(DATASET_PATH)

    # Keep Mathematics questions only
    df = df[
        df["subject"].astype(str).str.strip().str.lower()
        == "mathematics"
    ].copy()

    # Clean difficulty labels
    df["difficulty"] = (
        df["difficulty"]
        .astype(str)
        .str.strip()
        .str.capitalize()
    )

    df = df.dropna(
        subset=[
            "question_text",
            "question_type",
            "marks",
            "topic_name",
            "difficulty"
        ]
    ).copy()

    required_classes = ["Easy", "Medium", "Hard"]

    print("\nMathematics difficulty distribution:")
    print(df["difficulty"].value_counts())

    if not all(label in df["difficulty"].values for label in required_classes):
        print("\nTraining stopped: all three classes are required.")
        return

    counts = df["difficulty"].value_counts()

    if any(counts[label] < 2 for label in required_classes):
        print("Not enough examples in every difficulty class.")
        return

    # Prepare features
    X = df[
        [
            "question_text",
            "question_type",
            "marks",
            "topic_name"
        ]
    ].copy()

    X["marks"] = pd.to_numeric(X["marks"], errors="coerce")

    valid_rows = X["marks"].notna()

    X = X.loc[valid_rows]
    y = df.loc[valid_rows, "difficulty"]

    if y.value_counts().min() < 2:
        print("Not enough valid examples after cleaning.")
        return

    # Split dataset
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=42,
        stratify=y
    )

    # Preprocessing
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "text",
                TfidfVectorizer(
                    max_features=1000,
                    ngram_range=(1, 2)
                ),
                "question_text"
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

    # Build pipeline
    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "classifier",
                LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=42
            )
            )
        ]
    )

    # Train on training data only
    model.fit(X_train, y_train)

    # Evaluate on held-out test data
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    precision = precision_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    recall = recall_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    macro_f1 = f1_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    report = classification_report(
        y_test,
        predictions,
        labels=required_classes,
        output_dict=True,
        zero_division=0
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=required_classes
    )

    print("\n========== MATHEMATICS MODEL RESULTS ==========")

    print(f"Accuracy: {accuracy * 100:.2f}%")
    print(f"Macro Precision: {precision:.4f}")
    print(f"Macro Recall: {recall:.4f}")
    print(f"Macro F1 Score: {macro_f1:.4f}")

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            labels=required_classes,
            zero_division=0
        )
    )

    print("\nConfusion Matrix:")
    print(matrix)

    # Save evaluation metrics before final training
    metrics = {
        "model_type": "Experimental Mathematics",
        "dataset_size": int(len(X)),
        "training_size": int(len(X_train)),
        "testing_size": int(len(X_test)),
        "accuracy": float(accuracy),
        "macro_precision": float(precision),
        "macro_recall": float(recall),
        "macro_f1": float(macro_f1),
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "class_labels": required_classes,
        "class_distribution": {
            str(key): int(value)
            for key, value in y.value_counts().items()
        }
    }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    with open(METRICS_PATH, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)

    # Train final deployment model on all available data
    model.fit(X, y)

    joblib.dump(model, MODEL_PATH)

    print("\nMathematics model saved at:")
    print(MODEL_PATH)

    print("\nEvaluation metrics saved at:")
    print(METRICS_PATH)


if __name__ == "__main__":
    train_math_model()
