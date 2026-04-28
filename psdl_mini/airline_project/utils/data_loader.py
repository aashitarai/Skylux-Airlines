from typing import List, Tuple

import pandas as pd

REQUIRED_COLUMNS = [
    "customer_id",
    "age",
    "avg_flight_distance",
    "avg_departure_delay",
    "avg_arrival_delay",
    "avg_service_score",
    "avg_spending",
    "loyalty_score",
    "recency_days",
    "travel_frequency",
]


def load_and_validate_csv(csv_path: str) -> List[Tuple]:
    df = pd.read_csv(csv_path)

    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"CSV missing required columns: {missing}")

    df = df[REQUIRED_COLUMNS].copy()
    df = df.dropna()
    df = df.drop_duplicates(subset=["customer_id"])

    df["age"] = df["age"].astype(int)
    df["recency_days"] = df["recency_days"].astype(int)

    numeric_columns = [
        "avg_flight_distance",
        "avg_departure_delay",
        "avg_arrival_delay",
        "avg_service_score",
        "avg_spending",
        "loyalty_score",
        "travel_frequency",
    ]
    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna()

    return [
        (
            row["customer_id"],
            int(row["age"]),
            float(row["avg_flight_distance"]),
            float(row["avg_departure_delay"]),
            float(row["avg_arrival_delay"]),
            float(row["avg_service_score"]),
            float(row["avg_spending"]),
            float(row["loyalty_score"]),
            int(row["recency_days"]),
            float(row["travel_frequency"]),
        )
        for _, row in df.iterrows()
    ]
