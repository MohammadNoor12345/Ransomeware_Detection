"""
data_loader.py - loads dataset, maps columns to expected names, falls back to synthetic dataset
"""
import os
import pandas as pd
from typing import Tuple
from utils import generate_synthetic_dataset, ensure_columns, log
from config import DATA_PATH, RANDOM_STATE

EXPECTED_FEATURES = [
    "duration",
    "bytes_sent",
    "bytes_recv",
    "packets_sent",
    "packets_recv",
    "file_writes_per_sec",
    "suspicious_ext"
]

def load_dataset(path: str = DATA_PATH) -> pd.DataFrame:
    if path and os.path.exists(path):
        log(f"Loading dataset from {path}")
        df = pd.read_csv(path)
        # try to map common alternative column names
        mapping = {
            "orig_bytes": "bytes_sent",
            "resp_bytes": "bytes_recv",
            "duration_sec": "duration",
            "file_writes": "file_writes_per_sec",
            "suspicious": "suspicious_ext"
        }
        for k, v in mapping.items():
            if k in df.columns and v not in df.columns:
                df[v] = df[k]
        # Ensure expected columns exist
        df = ensure_columns(df, EXPECTED_FEATURES + ["label"])
        # If label is not binary numeric, try mapping
        if "label" in df.columns and df["label"].dtype == object:
            # map common labels
            df["label"] = df["label"].map(lambda x: 1 if str(x).lower() in ("ransomware", "malicious", "attack", "1", "true") else 0)
        return df
    else:
        log("Dataset not found on disk - generating synthetic dataset")
        return generate_synthetic_dataset(n=1000, seed=RANDOM_STATE)
