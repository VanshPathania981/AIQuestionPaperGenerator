
import json
import pickle
import numpy as np
import pandas as pd
import tensorflow as tf

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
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
np.random.seed(42)
tf.random.set_seed(42)
# ==========================================
# PATHS
# ==========================================

ML_DIR = Path(__file__).resolve().parent

DATA_PATH = ML_DIR / "verified_questions_dataset.csv"
GLOVE_PATH = ML_DIR.parent.parent / "embeddings" / "glove.6B.100d.txt"

MODEL_PATH = ML_DIR / "glove_bilstm_cs_model.keras"
TOKENIZER_PATH = ML_DIR / "glove_bilstm_tokenizer.pkl"
ENCODER_PATH = ML_DIR / "glove_bilstm_label_encoder.pkl"
METRICS_PATH = ML_DIR / "glove_bilstm_metrics.json"

# ==========================================
# SETTINGS
# ==========================================

MAX_WORDS = 10000
MAX_LENGTH = 100
EMBEDDING_DIM = 100
EPOCHS = 30
BATCH_SIZE = 8

# ==========================================
# LOAD DATASET
# ==========================================

print("Loading dataset...")

df = pd.read_csv(DATA_PATH)

required_columns = ["question_text", "difficulty"]

if not all(col in df.columns for col in required_columns):
    raise ValueError("Dataset is missing required columns.")

df = df.dropna(subset=required_columns).copy()

df["question_text"] = df["question_text"].astype(str).str.strip()
df["difficulty"] = df["difficulty"].astype(str).str.strip()

df = df[df["question_text"] != ""]

# Keep only Computer Science questions
if "subject" in df.columns:
    df = df[
        df["subject"].astype(str).str.strip().str.lower().isin(
            ["cs", "computer science"]
        )
    ].copy()

df = df[
    df["difficulty"].isin(["Easy", "Medium", "Hard"])
].copy()

print("Dataset size:", len(df))
print(df["difficulty"].value_counts())

# ==========================================
# ENCODE LABELS
# ==========================================

encoder = LabelEncoder()

y = encoder.fit_transform(df["difficulty"])
texts = df["question_text"].tolist()


# ==========================================
# TRAIN / TEST SPLIT
# ==========================================

X_train_text, X_test_text, y_train, y_test = train_test_split(
    texts,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

print("Training samples:", len(X_train_text))
print("Testing samples:", len(X_test_text))

# ==========================================
# TOKENIZATION (TRAINING DATA ONLY)
# ==========================================

print("\nTokenizing questions...")

tokenizer = Tokenizer(
    num_words=MAX_WORDS,
    oov_token="<OOV>"
)

# Fit tokenizer only on training questions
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

vocab_size = min(
    MAX_WORDS,
    len(tokenizer.word_index) + 1
)

print("Vocabulary size:", vocab_size)


# ==========================================
# LOAD GLOVE EMBEDDINGS
# ==========================================

print("\nLoading GloVe embeddings...")

embeddings_index = {}

with open(GLOVE_PATH, "r", encoding="utf-8") as file:

    for line in file:

        values = line.rstrip().split(" ")

        word = values[0]

        vector = np.asarray(
            values[1:],
            dtype="float32"
        )

        if len(vector) == EMBEDDING_DIM:
            embeddings_index[word] = vector

print("GloVe words loaded:", len(embeddings_index))

# ==========================================
# CREATE EMBEDDING MATRIX
# ==========================================

print("\nCreating embedding matrix...")

embedding_matrix = np.zeros(
    (vocab_size, EMBEDDING_DIM),
    dtype="float32"
)

matched_words = 0

for word, index in tokenizer.word_index.items():

    if index >= MAX_WORDS:
        continue

    vector = embeddings_index.get(word)

    if vector is not None:

        embedding_matrix[index] = vector
        matched_words += 1

print("Matched vocabulary words:", matched_words)

del embeddings_index

# ==========================================
# BUILD BILSTM MODEL
# ==========================================

print("\nBuilding GloVe + BiLSTM model...")

model = Sequential([
    Embedding(
        input_dim=vocab_size,
        output_dim=EMBEDDING_DIM,
        weights=[embedding_matrix],
        trainable=False,
        mask_zero=True
    ),

    Bidirectional(
        LSTM(32)
    ),

    Dropout(0.4),

    Dense(32, activation="relu"),

    Dropout(0.3),

    Dense(
        len(encoder.classes_),
        activation="softmax"
    )
])

model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)


model.summary()

# ==========================================
# TRAIN MODEL
# ==========================================

early_stopping = EarlyStopping(
    monitor="val_loss",
    patience=5,
    restore_best_weights=True
)

print("\nTraining started...")

history = model.fit(
    X_train,
    y_train,
    validation_split=0.2,
    epochs=EPOCHS,
    batch_size=BATCH_SIZE,
    callbacks=[early_stopping],
    verbose=1
)

# ==========================================
# EVALUATE MODEL
# ==========================================

print("\nEvaluating model...")

predictions = model.predict(X_test)

y_pred = np.argmax(predictions, axis=1)

accuracy = accuracy_score(y_test, y_pred)

macro_f1 = f1_score(
    y_test,
    y_pred,
    average="macro",
    zero_division=0
)

report = classification_report(
    y_test,
    y_pred,
    target_names=encoder.classes_,
    output_dict=True,
    zero_division=0
)

matrix = confusion_matrix(y_test, y_pred)

print("\nAccuracy:", accuracy)
print("Macro F1:", macro_f1)

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    target_names=encoder.classes_,
    zero_division=0
))

print("\nConfusion Matrix:")
print(matrix)

# ==========================================
# SAVE FILES
# ==========================================

model.save(MODEL_PATH)

with open(TOKENIZER_PATH, "wb") as file:
    pickle.dump(tokenizer, file)

with open(ENCODER_PATH, "wb") as file:
    pickle.dump(encoder, file)

metrics = {
    "model_type": "GloVe + Bidirectional LSTM",
    "dataset_size": int(len(df)),
    "training_size": int(len(X_train)),
    "testing_size": int(len(X_test)),
    "vocabulary_size": int(vocab_size),
    "glove_dimension": EMBEDDING_DIM,
    "matched_words": int(matched_words),
    "accuracy": float(accuracy),
    "macro_f1": float(macro_f1),
    "classification_report": report,
    "confusion_matrix": matrix.tolist(),
    "class_distribution": {
        str(key): int(value)
        for key, value in df["difficulty"].value_counts().items()
    }
}

with open(METRICS_PATH, "w") as file:
    json.dump(metrics, file, indent=4)

print("\n================================")
print("GloVe + BiLSTM training complete!")
print("Model saved:", MODEL_PATH)
print("Metrics saved:", METRICS_PATH)
print("================================")