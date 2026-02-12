"""
utils.py
Helpers: logging, plotting, synthetic data generation, safe file utils.
"""
from datetime import datetime
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Any

os.makedirs("models", exist_ok=True)
os.makedirs("outputs", exist_ok=True)
os.makedirs("outputs/forensic_logs", exist_ok=True)

def log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}")

def ensure_columns(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """
    Ensure required columns exist. If missing, fill with zeros.
    """
    for c in cols:
        if c not in df.columns:
            df[c] = 0
    return df

def plot_confusion_matrix(cm, classes, filename: str) -> None:
    plt.figure(figsize=(5,4))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=classes, yticklabels=classes)
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.title("Confusion Matrix")
    plt.tight_layout()
    plt.savefig(filename)
    plt.close()

def plot_training_metrics(history: dict, filename: str) -> None:
    """
    history is a dict with keys 'iteration' & 'accuracy' lists.
    """
    plt.figure(figsize=(6,3))
    plt.plot(history.get("iteration", []), history.get("accuracy", []), marker='o')
    plt.xlabel("Retrain Iteration")
    plt.ylabel("Accuracy")
    plt.title("Model Accuracy Over Retraining Iterations")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(filename)
    plt.close()

def generate_synthetic_dataset(n: int = 1000, seed: int = 42) -> pd.DataFrame:
    """
    Safe, reproducible synthetic dataset that mimics flow features used by architecture.
    Columns: duration, bytes_sent, bytes_recv, packets_sent, packets_recv, file_writes_per_sec, suspicious_ext, label
    """
    np.random.seed(seed)
    duration = np.random.exponential(scale=2.0, size=n)
    bytes_sent = np.random.exponential(scale=500, size=n)
    bytes_recv = np.random.exponential(scale=600, size=n)
    packets_sent = np.random.poisson(lam=10, size=n)
    packets_recv = np.random.poisson(lam=12, size=n)
    file_writes = np.random.poisson(lam=1, size=n)
    suspicious_ext = np.random.binomial(1, 0.05, size=n)
    label = ((file_writes > 3) & (suspicious_ext == 1)) | ((bytes_sent > 4000) & (duration > 5))
    df = pd.DataFrame({
        "duration": duration,
        "bytes_sent": bytes_sent,
        "bytes_recv": bytes_recv,
        "packets_sent": packets_sent,
        "packets_recv": packets_recv,
        "file_writes_per_sec": file_writes,
        "suspicious_ext": suspicious_ext,
        "label": label.astype(int)
    })
    return df

def safe_save_jsonl(path: str, record: Any) -> None:
    import json
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
