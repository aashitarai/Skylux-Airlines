import random
import string
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from db.db_connection import create_booking as create_booking_record, get_user_booking_stats
from services.pricing_service import get_discount_rate, get_history_discount_rate

# ─── Cities & Routes ───────────────────────────────────────────────────────
CITIES = [
    "New York", "London", "Paris", "Tokyo", "Los Angeles",
    "Sydney", "Chicago", "Miami", "San Francisco", "Dubai",
    "Singapore", "Hong Kong", "Toronto", "Berlin", "Rome",
    "Barcelona", "Amsterdam", "Istanbul", "Seoul", "Bangkok",
]

ROUTE_DISTANCES = {
    ("New York", "London"): 5570, ("London", "New York"): 5570,
    ("New York", "Paris"): 5830, ("Paris", "New York"): 5830,
    ("New York", "Tokyo"): 10850, ("Tokyo", "New York"): 10850,
    ("Los Angeles", "London"): 8760, ("London", "Los Angeles"): 8760,
    ("Los Angeles", "Tokyo"): 8800, ("Tokyo", "Los Angeles"): 8800,
    ("Los Angeles", "Sydney"): 12070, ("Sydney", "Los Angeles"): 12070,
    ("Chicago", "London"): 6350, ("London", "Chicago"): 6350,
    ("Chicago", "Paris"): 6680, ("Paris", "Chicago"): 6680,
    ("Chicago", "Tokyo"): 10150, ("Tokyo", "Chicago"): 10150,
    ("Miami", "London"): 7120, ("London", "Miami"): 7120,
    ("Miami", "Paris"): 7370, ("Paris", "Miami"): 7370,
    ("San Francisco", "London"): 8620, ("London", "San Francisco"): 8620,
    ("San Francisco", "Tokyo"): 8250, ("Tokyo", "San Francisco"): 8250,
    ("San Francisco", "Sydney"): 11940, ("Sydney", "San Francisco"): 11940,
    ("New York", "Chicago"): 1140, ("Chicago", "New York"): 1140,
    ("New York", "Los Angeles"): 3940, ("Los Angeles", "New York"): 3940,
    ("Chicago", "Miami"): 1910, ("Miami", "Chicago"): 1910,
    ("Dubai", "London"): 5470, ("London", "Dubai"): 5470,
    ("Dubai", "Singapore"): 5840, ("Singapore", "Dubai"): 5840,
    ("Singapore", "Tokyo"): 5320, ("Tokyo", "Singapore"): 5320,
    ("Hong Kong", "Tokyo"): 2880, ("Tokyo", "Hong Kong"): 2880,
    ("Hong Kong", "Bangkok"): 1690, ("Bangkok", "Hong Kong"): 1690,
    ("Seoul", "Tokyo"): 1160, ("Tokyo", "Seoul"): 1160,
    ("Berlin", "London"): 930, ("London", "Berlin"): 930,
    ("Rome", "Paris"): 1100, ("Paris", "Rome"): 1100,
    ("Barcelona", "Paris"): 830, ("Paris", "Barcelona"): 830,
    ("Amsterdam", "London"): 360, ("London", "Amsterdam"): 360,
    ("Istanbul", "London"): 2510, ("London", "Istanbul"): 2510,
    ("Toronto", "New York"): 570, ("New York", "Toronto"): 570,
    ("Toronto", "London"): 5710, ("London", "Toronto"): 5710,
    ("Sydney", "Singapore"): 6300, ("Singapore", "Sydney"): 6300,
    ("Sydney", "Tokyo"): 7820, ("Tokyo", "Sydney"): 7820,
    ("Bangkok", "Singapore"): 1430, ("Singapore", "Bangkok"): 1430,
    ("Bangkok", "Tokyo"): 4640, ("Tokyo", "Bangkok"): 4640,
    ("Dubai", "Tokyo"): 7930, ("Tokyo", "Dubai"): 7930,
    ("Dubai", "New York"): 11000, ("New York", "Dubai"): 11000,
    ("Dubai", "Paris"): 5240, ("Paris", "Dubai"): 5240,
    ("Seoul", "Bangkok"): 3720, ("Bangkok", "Seoul"): 3720,
    ("Seoul", "Singapore"): 4620, ("Singapore", "Seoul"): 4620,
    ("Hong Kong", "Singapore"): 2590, ("Singapore", "Hong Kong"): 2590,
    ("Hong Kong", "Dubai"): 5000, ("Dubai", "Hong Kong"): 5000,
    ("Berlin", "Paris"): 878, ("Paris", "Berlin"): 878,
    ("Rome", "London"): 1440, ("London", "Rome"): 1440,
    ("Barcelona", "London"): 1138, ("London", "Barcelona"): 1138,
    ("Amsterdam", "Paris"): 430, ("Paris", "Amsterdam"): 430,
    ("Istanbul", "Paris"): 2230, ("Paris", "Istanbul"): 2230,
    ("Istanbul", "Dubai"): 3040, ("Dubai", "Istanbul"): 3040,
    ("Toronto", "Chicago"): 700, ("Chicago", "Toronto"): 700,
    ("Miami", "Los Angeles"): 3750, ("Los Angeles", "Miami"): 3750,
    ("Miami", "New York"): 1760, ("New York", "Miami"): 1760,
    ("San Francisco", "New York"): 4120, ("New York", "San Francisco"): 4120,
    ("San Francisco", "Chicago"): 2980, ("Chicago", "San Francisco"): 2980,
    ("Los Angeles", "Chicago"): 2800, ("Chicago", "Los Angeles"): 2800,
}

# ─── Airlines with Aircraft ────────────────────────────────────────────────
AIRLINES = [
    {"name": "Emirates", "code": "EK", "multiplier": 1.18, "badge": "⭐⭐ Premium",
     "aircraft": ["Boeing 777-300ER", "Airbus A380-800"], "terminals": ["T3"]},
    {"name": "Singapore Airlines", "code": "SQ", "multiplier": 1.15, "badge": "⭐⭐ Premium",
     "aircraft": ["Airbus A350-900", "Boeing 787-10"], "terminals": ["T3", "T4"]},
    {"name": "Qatar Airways", "code": "QR", "multiplier": 1.12, "badge": "⭐⭐ Premium",
     "aircraft": ["Airbus A350-1000", "Boeing 777-300ER"], "terminals": ["T1"]},
    {"name": "British Airways", "code": "BA", "multiplier": 1.06, "badge": "⭐ Classic",
     "aircraft": ["Boeing 787-9", "Airbus A380-800"], "terminals": ["T5", "T3"]},
    {"name": "Lufthansa", "code": "LH", "multiplier": 1.04, "badge": "⭐ Classic",
     "aircraft": ["Airbus A350-900", "Boeing 747-8"], "terminals": ["T1", "T2"]},
    {"name": "Delta", "code": "DL", "multiplier": 1.03, "badge": "⭐ Classic",
     "aircraft": ["Airbus A330-900", "Boeing 767-400"], "terminals": ["T4", "T2"]},
    {"name": "United", "code": "UA", "multiplier": 1.01, "badge": "✈️ Standard",
     "aircraft": ["Boeing 787-9", "Boeing 777-200"], "terminals": ["T7", "T1"]},
    {"name": "American Airlines", "code": "AA", "multiplier": 1.00, "badge": "✈️ Standard",
     "aircraft": ["Boeing 777-300ER", "Airbus A321XLR"], "terminals": ["T8", "T4"]},
    {"name": "Air France", "code": "AF", "multiplier": 1.02, "badge": "✈️ Standard",
     "aircraft": ["Boeing 787-9", "Airbus A350-900"], "terminals": ["T2E", "T2F"]},
    {"name": "JetBlue", "code": "B6", "multiplier": 0.92, "badge": "💎 Value",
     "aircraft": ["Airbus A321neo", "Airbus A220-300"], "terminals": ["T5"]},
    {"name": "Southwest", "code": "WN", "multiplier": 0.88, "badge": "💎 Value",
     "aircraft": ["Boeing 737 MAX 8", "Boeing 737-800"], "terminals": ["T1"]},
]

CLASS_NAMES = ["Economy", "Premium Economy", "Business", "First"]
CLASS_MULTIPLIERS = {"Economy": 1.0, "Premium Economy": 1.7, "Business": 3.5, "First": 7.0}
CLASS_BADGES = {"Economy": "🟦", "Premium Economy": "🟨", "Business": "🟧", "First": "🟥"}

# Seat configurations by class
SEAT_LETTERS = {"Economy": "ABCDEF", "Premium Economy": "ABCDFG", "Business": "ACDFG", "First": "ADG"}

# Terminal & Gate mappings by city
CITY_TERMINALS = {
    "New York": ["T1", "T4", "T7", "T8"],
    "London": ["T2", "T3", "T4", "T5"],
    "Paris": ["T1", "T2E", "T2F"],
    "Tokyo": ["T1", "T2", "T3"],
    "Los Angeles": ["TBIT", "T4", "T5", "T6"],
    "Sydney": ["T1", "T2", "T3"],
    "Chicago": ["T1", "T3", "T5"],
    "Miami": ["D", "E", "F", "G"],
    "San Francisco": ["T1", "T2", "T3", "International G"],
    "Dubai": ["T1", "T2", "T3"],
    "Singapore": ["T1", "T2", "T3", "T4"],
    "Hong Kong": ["T1"],
    "Toronto": ["T1", "T3"],
    "Berlin": ["T1", "T2"],
    "Rome": ["T1", "T3"],
    "Barcelona": ["T1", "T2"],
    "Amsterdam": ["T1", "T2"],
    "Istanbul": ["T1", "T2"],
    "Seoul": ["T1", "T2"],
    "Bangkok": ["T1", "T2"],
}

MEAL_OPTIONS = {
    "Economy": ["Standard Meal", "Vegetarian", "Child Meal"],
    "Premium Economy": ["Gourmet Meal", "Asian Fusion", "Mediterranean", "Vegetarian Deluxe"],
    "Business": ["Chef's Tasting Menu", "Wagyu Beef", "Lobster Thermidor", "Vegan Fine Dining"],
    "First": ["Michelin-Star Tasting", "Caviar Service", "Wagyu A5", "Sommelier Pairing Menu"],
}

BAGGAGE_ALLOWANCE = {
    "Economy": "1 x 23kg checked bag + 7kg carry-on",
    "Premium Economy": "2 x 23kg checked bags + 10kg carry-on",
    "Business": "3 x 32kg checked bags + 15kg carry-on + priority handling",
    "First": "Unlimited checked bags + 20kg carry-on + personal valet service",
}


def get_distance(origin: str, destination: str) -> float:
    return float(ROUTE_DISTANCES.get((origin, destination), 2500))


def calculate_date_surge(depart_date: datetime) -> float:
    if depart_date.weekday() >= 5:
        return 1.15
    return 1.0


def _format_duration(minutes: int) -> str:
    h = minutes // 60
    m = minutes % 60
    return f"{h}h {m:02d}m"


def _assign_seat(travel_class: str) -> str:
    """Generate a realistic seat assignment."""
    letters = SEAT_LETTERS.get(travel_class, "ABCDEF")
    if travel_class == "First":
        row = random.randint(1, 4)
    elif travel_class == "Business":
        row = random.randint(5, 15)
    elif travel_class == "Premium Economy":
        row = random.randint(16, 28)
    else:
        row = random.randint(29, 55)
    letter = random.choice(letters)
    return f"{row}{letter}"


def _get_gate() -> str:
    """Generate a realistic gate number."""
    return f"{random.randint(1, 99)}{random.choice(['', 'A', 'B'])}"


def _get_terminal(city: str) -> str:
    """Get a realistic terminal for a city."""
    terminals = CITY_TERMINALS.get(city, ["T1", "T2", "T3"])
    return random.choice(terminals)


def _get_meal(travel_class: str) -> str:
    return random.choice(MEAL_OPTIONS.get(travel_class, ["Standard Meal"]))


def generate_flight_options(
    origin: str,
    destination: str,
    depart_date: datetime,
    travel_class: str,
    passengers: int,
    segment: str,
    loyalty_score: float,
    booking_count: int = 0,
    total_spent: float = 0.0,
) -> List[Dict]:
    """Generate 4-6 realistic flight options with personalized pricing and full details."""
    distance = get_distance(origin, destination)
    base_rate = distance * 0.42
    date_surge = calculate_date_surge(depart_date)
    class_mult = CLASS_MULTIPLIERS.get(travel_class, 1.0)
    segment_discount = get_discount_rate(segment, loyalty_score)
    history_discount = get_history_discount_rate(booking_count, total_spent)

    flight_time_min = int((distance / 820) * 60 + 45)

    random.seed(f"{origin}_{destination}_{depart_date.isoformat()}_{travel_class}")

    num_options = random.randint(4, 6)
    options = []
    used_times = set()

    for i in range(num_options):
        airline = random.choice(AIRLINES)
        attempts = 0
        while attempts < 50:
            dep_hour = random.randint(6, 22)
            dep_min = random.choice([0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55])
            time_key = (dep_hour, dep_min)
            if time_key not in used_times:
                used_times.add(time_key)
                break
            attempts += 1

        dep_time = depart_date.replace(hour=dep_hour, minute=dep_min)
        actual_flight_min = flight_time_min + random.randint(-10, 25)
        arr_time = dep_time + timedelta(minutes=actual_flight_min)

        aircraft = random.choice(airline["aircraft"])
        origin_terminal = _get_terminal(origin)
        dest_terminal = _get_terminal(destination)
        origin_gate = _get_gate()
        dest_gate = _get_gate()
        seat = _assign_seat(travel_class)
        meal = _get_meal(travel_class)
        baggage = BAGGAGE_ALLOWANCE.get(travel_class, "Standard allowance")
        boarding_time = dep_time - timedelta(minutes=45)

        # Price calculation
        airline_mult = airline["multiplier"]
        base_price = base_rate * class_mult * airline_mult * date_surge
        after_segment = base_price * (1 - segment_discount)
        final_price = after_segment * (1 - history_discount)

        per_passenger_final = round(final_price, 2)
        total_price = round(per_passenger_final * passengers, 2)
        savings = round(base_price - final_price, 2)
        savings_pct = round((savings / max(base_price, 1)) * 100, 1)

        flight_number = f"{airline['code']}{random.randint(10, 999)}"

        options.append({
            "id": flight_number,
            "flight_number": flight_number,
            "airline": airline["name"],
            "airline_code": airline["code"],
            "airline_badge": airline["badge"],
            "aircraft": aircraft,
            "origin": origin,
            "destination": destination,
            "origin_terminal": origin_terminal,
            "destination_terminal": dest_terminal,
            "origin_gate": origin_gate,
            "destination_gate": dest_gate,
            "departure_time": dep_time,
            "arrival_time": arr_time,
            "boarding_time": boarding_time,
            "duration_min": actual_flight_min,
            "duration_str": _format_duration(actual_flight_min),
            "travel_class": travel_class,
            "class_badge": CLASS_BADGES.get(travel_class, ""),
            "passengers": passengers,
            "distance_km": distance,
            "seat": seat,
            "meal": meal,
            "baggage": baggage,
            "base_price": round(base_price, 2),
            "segment_discount": segment_discount,
            "history_discount": history_discount,
            "discount_amount": savings,
            "discount_pct": savings_pct,
            "per_passenger": per_passenger_final,
            "total_price": total_price,
            "is_best": False,
        })

    # Mark best value (highest discount %, not just lowest price)
    if options:
        best = max(options, key=lambda x: (x["discount_pct"], -x["total_price"]))
        best_idx = options.index(best)
        options[best_idx]["is_best"] = True

    return options


def calculate_price(
    distance: float,
    segment: str,
    loyalty_score: float,
    booking_count: int = 0,
    total_spent: float = 0.0,
    surge_factor: float = 1.0,
) -> Dict[str, float]:
    base_price = distance * 5
    surge_price = base_price * surge_factor
    segment_discount = get_discount_rate(segment, loyalty_score)
    history_discount = get_history_discount_rate(booking_count, total_spent)

    after_segment = surge_price * (1 - segment_discount)
    final_price = after_segment * (1 - history_discount)

    return {
        "base_price": round(base_price, 2),
        "price_after_surge": round(surge_price, 2),
        "segment_discount_rate": segment_discount,
        "history_discount_rate": history_discount,
        "segment_savings": round(surge_price - after_segment, 2),
        "history_savings": round(after_segment - final_price, 2),
        "total_savings": round(surge_price - final_price, 2),
        "final_price": round(final_price, 2),
    }


def create_booking(
    user_id: int,
    flight_distance: float,
    price_paid: float,
    plan_used: str,
    segment: str,
    loyalty_score: float,
    status: str = "CONFIRMED",
    surge_factor: float = 1.0,
) -> Dict[str, float]:
    stats = get_user_booking_stats(user_id) if user_id else {"booking_count": 0, "total_spent": 0}
    booking_count = stats.get("booking_count", 0) or 0
    total_spent = stats.get("total_spent", 0) or 0

    pricing = calculate_price(
        distance=flight_distance,
        segment=segment,
        loyalty_score=loyalty_score,
        booking_count=booking_count,
        total_spent=total_spent,
        surge_factor=surge_factor,
    )
    create_booking_record(
        user_id=user_id,
        flight_distance=flight_distance,
        price_paid=pricing["final_price"],
        plan_used=plan_used,
        status=status,
    )
    return pricing

