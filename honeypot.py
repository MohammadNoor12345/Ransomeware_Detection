"""
honeypot.py
Simulated honeypot behaviors. High-interaction returns forensic detail (simulated).
Low-interaction returns a light observation.
All data written to outputs/forensic_logs as JSON lines.
"""
import random
import time
import json
import os
from utils import safe_save_jsonl, log
from config import FORENSIC_DIR

os.makedirs(FORENSIC_DIR, exist_ok=True)

def low_interaction_honeypot(flow_id: int, features: list, prob: float) -> dict:
    """
    Simulate light monitoring: record observed filenames and minor changes.
    """
    record = {
        "flow_id": flow_id,
        "timestamp": time.time(),
        "type": "low",
        "prob": prob,
        "features": list(map(float, features)),
        "observed_files": ["readme.txt", "holiday.jpg"],
        "minor_changes": bool(random.random() < 0.3)
    }
    filename = os.path.join(FORENSIC_DIR, f"low_{int(time.time())}.log")
    safe_save_jsonl(filename, record)
    log(f"Low honeypot logged: flow {flow_id}")
    return record

def high_interaction_honeypot(flow_id: int, features: list, prob: float) -> dict:
    """
    Simulate deep capture inside VM: collect file encryptions, processes, network contacts.
    This is simulated synthetic forensic data (safe).
    """
    record = {
        "flow_id": flow_id,
        "timestamp": time.time(),
        "type": "high",
        "prob": prob,
        "features": list(map(float, features)),
        "forensic": {
            "file_changes": [f"file_{random.randint(1,300)}.enc" for _ in range(random.randint(2,6))],
            "running_processes": [f"proc_{random.randint(100,999)}.exe" for _ in range(random.randint(1,4))],
            "network_contacts": [f"203.0.113.{random.randint(1,254)}" for _ in range(random.randint(1,3))],
            "encryption_rate": round(random.random() * 1.0, 3)
        }
    }
    filename = os.path.join(FORENSIC_DIR, f"high_{int(time.time())}.log")
    safe_save_jsonl(filename, record)
    log(f"High honeypot logged: flow {flow_id} (forensic captured)")
    return record
