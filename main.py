"""
main.py
Top-level CLI:
  python main.py train         -> trains model using data/flows.csv or synthetic fallback
  python main.py run --n 200   -> runs simulation of n flows using trained model
"""
import argparse
import numpy as np
from data_loader import load_dataset, EXPECTED_FEATURES
from bayes_model import train_and_save, load_model, retrain_with_forensic_records
from sdn_controller import process_flow
from utils import generate_synthetic_dataset, log
from config import DATA_PATH
import pandas as pd

def train_command(args):
    log("START: training")
    acc = train_and_save(args.data)
    log(f"FINISH: training (accuracy={acc:.4f})")

def run_command(args):
    log("START: run simulation")
    model = load_model()
    # Load real dataset if exists else generate synthetic flows
    if args.data and args.data != "" and (pd.io.common.file_exists(args.data)):
        df = load_dataset(args.data)
        X = df[EXPECTED_FEATURES].values
    else:
        df = generate_synthetic_dataset(n=args.n)
        X = df[EXPECTED_FEATURES].values
    simulated = min(len(X), args.n)
    new_forensic_records = []
    for i in range(simulated):
        features = X[i].tolist()
        res = process_flow(model, i, features)
        if res["route"] == "high":
            # For demonstration we create labeled forensic sample and append to retrain list
            rec = {**{k: v for k, v in zip(EXPECTED_FEATURES, features)}, "label": 1}
            new_forensic_records.append(rec)
    # If we captured anything in high honeypot, retrain
    if new_forensic_records:
        log(f"Captured {len(new_forensic_records)} forensic records -> retraining model (simulated)")
        df_new = pd.DataFrame(new_forensic_records)
        new_acc = retrain_with_forensic_records(df_new)
        log(f"Retrain complete | new accuracy: {new_acc:.4f}")
    else:
        log("No high-interaction captures -> no retrain needed")
    log("FINISH: run simulation")

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    ptrain = sub.add_parser("train")
    ptrain.add_argument("--data", type=str, default=DATA_PATH, help="Path to dataset csv (optional).")
    prun = sub.add_parser("run")
    prun.add_argument("--data", type=str, default="", help="Path to dataset csv to simulate runs from. If omitted uses synthetic.")
    prun.add_argument("--n", type=int, default=200, help="Number of flows to simulate.")
    args = parser.parse_args()

    if args.cmd == "train":
        train_command(args)
    elif args.cmd == "run":
        run_command(args)

if __name__ == "__main__":
    main()
