import pandas as pd

df = pd.read_csv("data/airline_customer_ml.csv")
print("Shape:", df.shape)
print("Columns:", df.columns.tolist())
print("\nTop 10 by travel_frequency:")
print(df.nlargest(10, "travel_frequency")[["customer_id", "age", "avg_flight_distance", "avg_spending", "loyalty_score", "travel_frequency"]].to_string())
print("\nBottom 5 by travel_frequency:")
print(df.nsmallest(5, "travel_frequency")[["customer_id", "age", "avg_flight_distance", "avg_spending", "loyalty_score", "travel_frequency"]].to_string())
print("\nTravel frequency distribution:")
print(df["travel_frequency"].describe())

