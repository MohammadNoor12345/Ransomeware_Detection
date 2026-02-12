"""
sdn_controller.py
Simulated SDN controller: get features, call model predict, route traffic to honeypots based on threshold.
"""
from bayes_model import predict_proba_single
from honeypot import low_interaction_honeypot, high_interaction_honeypot
from config import THRESHOLD
from utils import log

def process_flow(model, flow_id: int, feature_vector: list) -> dict:
    """
    model: loaded pipeline
    feature_vector: list or array matching EXPECTED_FEATURES order
    Returns a dict with route info & forensic record (if any)
    """
    prob = predict_proba_single(model, feature_vector)
    log(f"SDN decision: flow {flow_id} | prob={prob:.3f}")
    if prob >= THRESHOLD:
        # route to high-interaction
        forensic = high_interaction_honeypot(flow_id, feature_vector, prob)
        route = "high"
    else:
        forensic = low_interaction_honeypot(flow_id, feature_vector, prob)
        route = "low"
    return {"flow_id": flow_id, "route": route, "prob": prob, "forensic": forensic}
