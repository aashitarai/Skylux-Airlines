import os

from db.db_connection import insert_customer_data_from_csv
from utils.data_loader import load_and_validate_csv


def main():
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "airline_customer_ml.csv")
    records = load_and_validate_csv(csv_path)
    print(f"Validated rows to insert: {len(records)}")

    affected = insert_customer_data_from_csv(records)
    print(f"MySQL upsert row operations: {affected}")
    print("CSV data loaded into customer_features.")


if __name__ == "__main__":
    main()
