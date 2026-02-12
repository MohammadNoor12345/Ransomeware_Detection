# config.py - central config, small and safe
MODEL_PATH = "models/bayes_model.joblib"
DATA_PATH = "data/flows.csv"
OUTPUT_DIR = "outputs"
FORENSIC_DIR = f"{OUTPUT_DIR}/forensic_logs"
RANDOM_STATE = 42
THRESHOLD = 0.80   # probability threshold to route to high-interaction honeypot
