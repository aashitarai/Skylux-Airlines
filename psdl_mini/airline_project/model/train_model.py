import os
import pickle

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

from db.db_connection import get_customer_features

FEATURE_COLUMNS = [
    "age",
    "avg_flight_distance",
    "avg_departure_delay",
    "avg_arrival_delay",
    "avg_service_score",
    "avg_spending",
    "loyalty_score",
    "recency_days",
]
TARGET_COLUMN = "travel_frequency"


def train_and_save_model():
    rows = get_customer_features(limit=1000000)
    if not rows:
        raise RuntimeError("No customer data found in MySQL. Run db/seed_data.py first.")

    df = pd.DataFrame(rows)
    x = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]

    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1)
    model.fit(x_train, y_train)

    predictions = model.predict(x_test)
    mae = mean_absolute_error(y_test, predictions)
    print(f"Model MAE: {mae:.4f}")

    payload = {
        "model": model,
        "feature_columns": FEATURE_COLUMNS,
        "mae": mae,
        "feature_importances": dict(zip(FEATURE_COLUMNS, model.feature_importances_)),
    }

    output_path = os.path.join(os.path.dirname(__file__), "model.pkl")
    with open(output_path, "wb") as file:
        pickle.dump(payload, file)
    print(f"Model saved to: {output_path}")
    return mae


if __name__ == "__main__":
    train_and_save_model()
