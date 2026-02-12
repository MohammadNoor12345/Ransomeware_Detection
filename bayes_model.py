"""
bayes_model.py
Training, evaluation, predict, retrain functions for Gaussian Naive Bayes model.
"""
from typing import Tuple, Optional
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, accuracy_score, classification_report
import joblib
import os
from data_loader import load_dataset, EXPECTED_FEATURES
from utils import plot_confusion_matrix, plot_training_metrics, log
from config import MODEL_PATH, RANDOM_STATE, OUTPUT_DIR
import numpy as np

# keep a tiny history file during runtime
_training_history = {"iteration": [], "accuracy": []}

def _make_pipeline() -> Pipeline:
    return Pipeline([
        ("scaler", StandardScaler()),
        ("clf", GaussianNB())
    ])

def train_and_save(path: Optional[str] = None, test_size: float = 0.25) -> float:
    df = load_dataset(path)
    X = df[EXPECTED_FEATURES].values
    y = df["label"].values
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=RANDOM_STATE, stratify=(y if len(np.unique(y))>1 else None))
    pipeline = _make_pipeline()
    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)
    log(f"Trained Bayesian model | Accuracy: {acc*100:.2f}%")
    # persist
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    # save cm & history
    plot_confusion_matrix(cm, ["Normal","Ransomware"], f"{OUTPUT_DIR}/confusion_matrix.png")
    _training_history["iteration"].append(len(_training_history["iteration"]) + 1)
    _training_history["accuracy"].append(acc)
    plot_training_metrics(_training_history, f"{OUTPUT_DIR}/training_metrics.png")
    # print classification report
    print("\nClassification Report:\n", classification_report(y_test, y_pred, digits=4))
    return float(acc)

def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError("Model not found. Run training first.")
    log("Loading model from disk")
    return joblib.load(MODEL_PATH)

def predict_proba_single(model, features: list|tuple|np.ndarray) -> float:
    """
    Accepts a single feature vector in order EXPECTED_FEATURES and returns probability of class 1.
    """
    arr = np.asarray(features).reshape(1, -1)
    probs = model.predict_proba(arr)
    # ensure we return probability for class '1' — model.classes_ tells order
    if 1 in model.named_steps["clf"].classes_:
        idx = list(model.named_steps["clf"].classes_).index(1)
    else:
        idx = 1 if probs.shape[1] > 1 else 0
    return float(probs[0, idx])

def retrain_with_forensic_records(new_records_df):
    """
    Append new forensic-labeled records and retrain model.
    new_records_df must have EXPECTED_FEATURES + 'label'
    """
    # load existing dataset (will return synthetic if not present)
    df_existing = load_dataset()
    df_combined = os.path.join("data", "combined_tmp.csv")
    combined = pd.concat([df_existing, new_records_df], ignore_index=True)
    combined.to_csv("data/flows_combined.csv", index=False)
    log("Retraining model with appended forensic records...")
    return train_and_save("data/flows_combined.csv")
