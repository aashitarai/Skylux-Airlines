"""Seed dummy user accounts from CSV frequent flyers + generate fake booking history."""
import os
import random
from datetime import datetime, timedelta

import pandas as pd

from db.db_connection import create_booking, get_user, insert_user_with_id
from services.booking_service import DESTINATIONS


def load_csv():
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "airline_customer_ml.csv")
    return pd.read_csv(csv_path)


def pick_dummy_accounts(df: pd.DataFrame, n: int = 10):
    """Pick top frequent flyers + some premium travelers as dummy accounts."""
    # Sort by travel_frequency descending, pick top n
    top = df.sort_values("travel_frequency", ascending=False).head(n)
    accounts = []
    for _, row in top.iterrows():
        accounts.append({
            "customer_id": row["customer_id"],
            "username": row["customer_id"].lower(),
            "password": "password123",
            "age": int(row["age"]),
            "travel_frequency": float(row["travel_frequency"]),
            "avg_flight_distance": float(row["avg_flight_distance"]),
            "loyalty_score": float(row["loyalty_score"]),
            "customer_segment": row.get("customer_segment", "Frequent traveler"),
        })
    return accounts


def generate_fake_bookings(user_id: int, account: dict, count: int = 5):
    """Generate fake past bookings for a dummy user."""
    destinations = list(DESTINATIONS.keys())
    base_dist = account["avg_flight_distance"]
    
    for i in range(count):
        dest = random.choice(destinations)
        dist = DESTINATIONS[dest]
        # Price roughly based on distance * 5 with some variance
        base_price = dist * 5
        # Apply some random discount
        discount = random.uniform(0.0, 0.25)
        price = base_price * (1 - discount)
        
        # Random past date within last 180 days
        days_ago = random.randint(1, 180)
        booking_date = datetime.now() - timedelta(days=days_ago)
        
        create_booking(
            user_id=user_id,
            flight_distance=float(dist),
            price_paid=round(price, 2),
            plan_used="Basic Pay-As-You-Fly",
            status=random.choice(["CONFIRMED", "CONFIRMED", "CONFIRMED", "CANCELLED"]),
        )


def main():
    df = load_csv()
    accounts = pick_dummy_accounts(df, n=10)
    
    print(f"Creating {len(accounts)} dummy accounts...")
    for acc in accounts:
        existing = get_user(acc["username"])
        if existing:
            print(f"  User {acc['username']} already exists, skipping.")
            continue
        
        user_id = insert_user_with_id(acc["username"], acc["password"])
        if user_id:
            # Generate 3-8 fake bookings per user
            booking_count = random.randint(3, 8)
            generate_fake_bookings(user_id, acc, count=booking_count)
            print(f"  Created {acc['username']} (id={user_id}) with {booking_count} fake bookings.")
        else:
            print(f"  Failed to create {acc['username']}.")
    
    print("Done seeding dummy users.")


if __name__ == "__main__":
    main()

