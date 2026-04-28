import os
import pickle
from typing import Dict

import numpy as np
import pandas as pd

from services.pricing_service import classify_customer, recommend_plan


def _model_path() -> str:
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), "model", "model.pkl")


def load_model() -> Dict:
    path = _model_path()
    if not os.path.exists(path):
        raise FileNotFoundError("Model not found. Run python model/train_model.py")
    with open(path, "rb") as file:
        return pickle.load(file)


def predict(features: Dict[str, float]) -> Dict:
    payload = load_model()
    model = payload["model"]
    feature_columns = payload["feature_columns"]

    # Fix sklearn warning: use DataFrame with proper column names
    feature_df = pd.DataFrame([[features[column] for column in feature_columns]], columns=feature_columns)
    predicted_frequency = float(model.predict(feature_df)[0])
    segment = classify_customer(predicted_frequency)
    recommended = recommend_plan(segment, float(features["loyalty_score"]))

    return {
        "predicted_travel_frequency": predicted_frequency,
        "customer_segment": segment,
        "recommended_plan": recommended,
        "feature_importances": payload.get("feature_importances", {}),
        "mae": payload.get("mae"),
    }
