
import pandas as pd
import numpy as np
import json
import tensorflow as tf

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import (
    Embedding,
    Bidirectional,
    LSTM,
    Dense,
    Dropout
)
from tensorflow.keras.callbacks import EarlyStopping

# Paths
ML_DIR = Path(__file__).resolve().parent
DATA_PATH = ML_DIR  / "verified_questions_dataset.csv"
MODEL_DIR = ML_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Reproducibility
np.random.seed(42)
tf.random.set_seed(42)

# Load dataset
df = pd.read_csv(DATA_PATH)

# Keep verified Computer Science questions
df["subject"] = df["subject"].astype(str).str.strip().str.lower()

df = df[
    df["subject"].isin([
        "computer science",
        "cs",
        "data structures",
        "data structures and algorithms"
    ])
].copy()

# Clean data
df = df.dropna(subset=["question_text", "difficulty"])
df["question_text"] = df["question_text"].astype(str).str.strip()
df["difficulty"] = df["difficulty"].astype(str).str.strip().str.title()

df = df[
    df["difficulty"].isin(["Easy", "Medium", "Hard"])
]

print("Dataset size:", len(df))
print("\nClass distribution:")
print(df["difficulty"].value_counts())

# Features and labels
X = df["question_text"].values
y = df["difficulty"].values

# Encode labels
encoder = LabelEncoder()
y_encoded = encoder.fit_transform(y)

# ==========================================
# TRAIN / TEST SPLIT
# ==========================================
# Convert pandas Arrow data into standard Python/NumPy data
# ==========================================
# TRAIN / TEST SPLIT
# ==========================================

# Convert to standard NumPy arrays
X = np.asarray(X, dtype=str)
y_encoded = np.asarray(y_encoded)

X_train_text, X_test_text, y_train, y_test = train_test_split(
    X,
    y_encoded,
    test_size=0.25,
    random_state=42,
    stratify=y_encoded
)

print("Training samples:", len(X_train_text))
print("Testing samples:", len(X_test_text))

# ==========================================
# TOKENIZATION (TRAINING DATA ONLY)
# ==========================================

MAX_WORDS = 5000
MAX_LENGTH = 100

tokenizer = Tokenizer(
    num_words=MAX_WORDS,
    oov_token="<OOV>"
)

# Fit only on training questions
tokenizer.fit_on_texts(X_train_text)

X_train_sequences = tokenizer.texts_to_sequences(X_train_text)
X_test_sequences = tokenizer.texts_to_sequences(X_test_text)

X_train = pad_sequences(
    X_train_sequences,
    maxlen=MAX_LENGTH,
    padding="post",
    truncating="post"
)

X_test = pad_sequences(
    X_test_sequences,
    maxlen=MAX_LENGTH,
    padding="post",
    truncating="post"
)



# Build BiLSTM
model = Sequential([
    Embedding(
        input_dim=MAX_WORDS,
        output_dim=64,
        input_length=MAX_LENGTH,
        mask_zero=True
    ),

    Bidirectional(
        LSTM(32)
    ),

    Dropout(0.3),

    Dense(32, activation="relu"),

    Dropout(0.2),

    Dense(len(encoder.classes_), activation="softmax")
])

model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

# Explicitly build the model
model.build(input_shape=(None, MAX_LENGTH))

print("Model built:", model.built)
print("Input shape:", model.input_shape)

model.summary()

# Early stopping
early_stopping = EarlyStopping(
    monitor="val_loss",
    patience=5,
    restore_best_weights=True
)

# Training
history = model.fit(
    X_train,
    y_train,
    validation_split=0.2,
    epochs=30,
    batch_size=8,
    callbacks=[early_stopping],
    verbose=1
)

# Evaluation
predictions = model.predict(X_test)
predicted_classes = np.argmax(predictions, axis=1)

accuracy = accuracy_score(y_test, predicted_classes)
macro_f1 = f1_score(
    y_test,
    predicted_classes,
    average="macro",
    zero_division=0
)

report = classification_report(
    y_test,
    predicted_classes,
    target_names=encoder.classes_,
    zero_division=0,
    output_dict=True
)

print("\nAccuracy:", round(accuracy * 100, 2), "%")
print("Macro F1:", round(macro_f1, 4))

print("\nClassification Report:")
print(classification_report(
    y_test,
    predicted_classes,
    target_names=encoder.classes_,
    zero_division=0
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predicted_classes))

# Save model and preprocessing objects
model.save(MODEL_DIR / "bilstm_cs_model.keras")

import joblib

joblib.dump(
    tokenizer,
    MODEL_DIR / "bilstm_tokenizer.pkl"
)

joblib.dump(
    encoder,
    MODEL_DIR / "bilstm_label_encoder.pkl"
)

# Save metrics
metrics = {
    "model_type": "BiLSTM",
    "subject": "Computer Science",
    "dataset_size": int(len(df)),
    "training_size": int(len(X_train)),
    "testing_size": int(len(X_test)),
    "accuracy": float(accuracy),
    "macro_f1": float(macro_f1),
    "classification_report": report,
    "class_distribution": {
        str(k): int(v)
        for k, v in df["difficulty"].value_counts().items()
    }
}

with open(
    MODEL_DIR / "bilstm_cs_metrics.json",
    "w"
) as file:
    json.dump(metrics, file, indent=4)

print("\nBiLSTM training completed successfully!")
