"""Realistic seasonal weather generator for destinations."""
import random
from datetime import datetime
from typing import Dict

# Climate profiles by city
def get_weather_for_city(city: str, date: datetime = None) -> Dict:
    """Generate realistic weather for a city based on season."""
    if date is None:
        date = datetime.now()

    month = date.month

    # Base climate data: (avg_temp_range, humidity_range, common_conditions, season_note)
    CLIMATES = {
        "New York":     {"summer": (24, 30), "winter": (-2, 5),  "rainy": [5,6,7,8], "conditions": ["Sunny", "Partly Cloudy", "Cloudy", "Light Rain"]},
        "London":       {"summer": (18, 25), "winter": (2, 8),   "rainy": [9,10,11,12,1,2], "conditions": ["Overcast", "Light Rain", "Drizzle", "Partly Cloudy"]},
        "Paris":        {"summer": (20, 28), "winter": (3, 9),   "rainy": [10,11,12,1], "conditions": ["Partly Cloudy", "Sunny", "Light Rain", "Overcast"]},
        "Tokyo":        {"summer": (26, 33), "winter": (4, 10),  "rainy": [6,7,9], "conditions": ["Humid", "Partly Cloudy", "Rainy", "Sunny"]},
        "Los Angeles":  {"summer": (22, 30), "winter": (12, 20), "rainy": [1,2,3], "conditions": ["Sunny", "Clear", "Partly Cloudy", "Mild"]},
        "Sydney":       {"summer": (24, 32), "winter": (10, 17), "rainy": [3,4,5,6], "conditions": ["Sunny", "Clear", "Partly Cloudy", "Breezy"]},
        "Chicago":      {"summer": (22, 30), "winter": (-8, 2),  "rainy": [4,5,6], "conditions": ["Partly Cloudy", "Windy", "Sunny", "Snow Possible"]},
        "Miami":        {"summer": (28, 33), "winter": (20, 26), "rainy": [6,7,8,9], "conditions": ["Sunny", "Humid", "Partly Cloudy", "Thunderstorm"]},
        "San Francisco":{"summer": (16, 22), "winter": (8, 15),  "rainy": [11,12,1,2,3], "conditions": ["Foggy", "Partly Cloudy", "Sunny", "Breezy"]},
        "Dubai":        {"summer": (35, 45), "winter": (18, 26), "rainy": [], "conditions": ["Sunny", "Hot", "Clear", "Dry"]},
        "Singapore":    {"summer": (27, 32), "winter": (25, 30), "rainy": [11,12,1,2], "conditions": ["Humid", "Thunderstorm", "Partly Cloudy", "Warm"]},
        "Hong Kong":    {"summer": (28, 33), "winter": (14, 20), "rainy": [5,6,7,8], "conditions": ["Humid", "Partly Cloudy", "Rainy", "Warm"]},
        "Toronto":      {"summer": (20, 28), "winter": (-6, 0),  "rainy": [4,5,6], "conditions": ["Partly Cloudy", "Sunny", "Cold", "Snow Possible"]},
        "Berlin":       {"summer": (19, 26), "winter": (-2, 4),  "rainy": [10,11,12], "conditions": ["Overcast", "Partly Cloudy", "Light Rain", "Cool"]},
        "Rome":         {"summer": (25, 33), "winter": (6, 12),  "rainy": [11,12,1,2], "conditions": ["Sunny", "Clear", "Partly Cloudy", "Mild"]},
        "Barcelona":    {"summer": (24, 30), "winter": (8, 14),  "rainy": [9,10,11], "conditions": ["Sunny", "Clear", "Partly Cloudy", "Warm"]},
        "Amsterdam":    {"summer": (18, 24), "winter": (2, 7),   "rainy": [10,11,12,1], "conditions": ["Overcast", "Light Rain", "Partly Cloudy", "Cool"]},
        "Istanbul":     {"summer": (24, 30), "winter": (5, 10),  "rainy": [11,12,1,2], "conditions": ["Partly Cloudy", "Sunny", "Cool", "Breezy"]},
        "Seoul":        {"summer": (24, 30), "winter": (-6, 2),  "rainy": [6,7,8], "conditions": ["Humid", "Partly Cloudy", "Rainy", "Cold"]},
        "Bangkok":      {"summer": (30, 36), "winter": (25, 32), "rainy": [5,6,7,8,9], "conditions": ["Hot", "Humid", "Thunderstorm", "Sunny"]},
    }

    data = CLIMATES.get(city, CLIMATES["New York"])
    is_summer = month in [6, 7, 8]
    is_winter = month in [12, 1, 2]

    if is_summer:
        t_min, t_max = data["summer"]
    elif is_winter:
        t_min, t_max = data["winter"]
    else:
        # Spring/autumn - average
        s_min, s_max = data["summer"]
        w_min, w_max = data["winter"]
        t_min = (s_min + w_min) / 2
        t_max = (s_max + w_max) / 2

    temp = round(random.uniform(t_min, t_max), 1)
    humidity = random.randint(40, 90)

    # Bias conditions toward season
    conditions = data["conditions"]
    if month in data.get("rainy", []):
        condition = random.choice(conditions[:2])  # More likely rainy/overcast
    else:
        condition = random.choice(conditions)

    # Packing recommendation
    if temp > 30:
        pack = "Light cotton clothing, sunscreen, sunglasses, stay hydrated"
    elif temp > 22:
        pack = "T-shirts, light layers, comfortable walking shoes"
    elif temp > 12:
        pack = "Light jacket or sweater, jeans, comfortable shoes"
    elif temp > 0:
        pack = "Warm coat, scarf, gloves, insulated boots"
    else:
        pack = "Heavy winter coat, thermal layers, warm hat, insulated boots"

    if "Rain" in condition or "Thunderstorm" in condition:
        pack += ", umbrella and waterproof jacket recommended"
    if "Snow" in condition:
        pack += ", snow gear essential"
    if "Humid" in condition:
        pack += ", breathable fabrics advised"

    return {
        "city": city,
        "temperature_c": temp,
        "temperature_f": round(temp * 9/5 + 32, 1),
        "condition": condition,
        "humidity": humidity,
        "packing_tip": pack,
        "month": date.strftime("%B"),
    }

