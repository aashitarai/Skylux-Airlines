"""Pricing, tiers, discounts, and plan recommendations for SkyLux Airlines."""


def classify_customer(predicted_travel_frequency: float) -> str:
    if predicted_travel_frequency <= 3:
        return "Occasional Traveler"
    if predicted_travel_frequency <= 5:
        return "Regular Traveler"
    if predicted_travel_frequency <= 8:
        return "Frequent Traveler"
    return "Premium Traveler"


PLAN_DESCRIPTIONS = {
    "Platinum Elite Yearly": "Unlimited flights, VIP lounge access, priority boarding, complimentary upgrades, dedicated concierge",
    "Platinum Yearly": "24 flights/year, business lounge access, priority check-in, free seat selection",
    "Gold Monthly": "4 flights/month, express security, complimentary meals, 1 free checked bag",
    "Silver Flex": "Pay-per-flight with 15% off all routes, free seat selection, priority support",
    "Bronze Pay-As-You-Fly": "Flexible booking, no commitment, best available fares, easy cancellation",
}


def recommend_plan(segment: str, loyalty_score: float) -> str:
    """Return short plan name based on segment and loyalty."""
    if segment == "Premium Traveler" and loyalty_score >= 80:
        return "Platinum Elite Yearly"
    if segment == "Premium Traveler":
        return "Platinum Yearly"
    if segment == "Frequent Traveler" and loyalty_score >= 65:
        return "Gold Monthly"
    if segment == "Frequent Traveler":
        return "Gold Monthly"
    if segment == "Regular Traveler":
        return "Silver Flex"
    return "Bronze Pay-As-You-Fly"


def get_plan_description(plan_name: str) -> str:
    """Return full description for a plan name."""
    return PLAN_DESCRIPTIONS.get(plan_name, plan_name)


def get_discount_rate(segment: str, loyalty_score: float) -> float:
    if segment == "Premium Traveler" and loyalty_score >= 80:
        return 0.25
    if segment == "Premium Traveler":
        return 0.20
    if segment == "Frequent Traveler" and loyalty_score >= 65:
        return 0.15
    if segment == "Frequent Traveler":
        return 0.10
    if segment == "Regular Traveler":
        return 0.05
    return 0.0


def get_history_discount_rate(booking_count: int, total_spent: float) -> float:
    """Extra discount based on user's booking history (loyalty rewards)."""
    if booking_count >= 100 and total_spent >= 25000:
        return 0.22
    if booking_count >= 60 and total_spent >= 15000:
        return 0.18
    if booking_count >= 40 and total_spent >= 10000:
        return 0.15
    if booking_count >= 25 and total_spent >= 6000:
        return 0.12
    if booking_count >= 15 and total_spent >= 3500:
        return 0.10
    if booking_count >= 10 and total_spent >= 2000:
        return 0.08
    if booking_count >= 6 and total_spent >= 1000:
        return 0.05
    if booking_count >= 3 and total_spent >= 400:
        return 0.03
    return 0.0


# ─── Expanded Loyalty Tiers ────────────────────────────────────────────────

TIERS = [
    ("Bronze",    0,    0),
    ("Silver",    3,    400),
    ("Gold",      6,    1000),
    ("Platinum",  10,   2000),
    ("Diamond",   15,   3500),
    ("Elite",     25,   6000),
    ("Royal",     40,   10000),
    ("Legend",    60,   16000),
    ("Immortal",  100,  25000),
]


def get_loyalty_tier(booking_count: int, total_spent: float) -> str:
    current = "Bronze"
    for tier_name, req_count, req_spent in TIERS:
        if booking_count >= req_count and total_spent >= req_spent:
            current = tier_name
    return current


def get_tier_progress(booking_count: int, total_spent: float) -> dict:
    """Returns progress info for next loyalty tier."""
    current_tier = get_loyalty_tier(booking_count, total_spent)
    for i, (tier_name, req_count, req_spent) in enumerate(TIERS):
        if tier_name == current_tier and i + 1 < len(TIERS):
            next_name, next_count, next_spent = TIERS[i + 1]
            bookings_needed = max(0, next_count - booking_count)
            spent_needed = max(0, next_spent - total_spent)
            return {
                "next_tier": next_name,
                "bookings_needed": bookings_needed,
                "spent_needed": spent_needed,
                "next_count": next_count,
                "next_spent": next_spent,
            }
    return {"next_tier": "Max", "bookings_needed": 0, "spent_needed": 0, "next_count": 0, "next_spent": 0}


def get_tier_benefits(tier: str) -> str:
    """Return human-readable benefits for each tier."""
    benefits = {
        "Bronze": "✈️ Basic fares, standard check-in, email support",
        "Silver": "🥈 5% extra discount, free seat selection, priority email support",
        "Gold": "🥇 8% extra discount, express security, 1 free checked bag, lounge access (select airports)",
        "Platinum": "💎 12% extra discount, priority boarding, all lounge access, complimentary upgrades",
        "Diamond": "💠 15% extra discount, dedicated check-in, free cancellation, chauffeur service",
        "Elite": "👑 18% extra discount, VIP terminal access, personal travel manager, guaranteed upgrades",
        "Royal": "👑✨ 20% extra discount, private jet options, concierge booking, companion upgrades",
        "Legend": "🏆 22% extra discount, lifetime lounge pass, name a plane, invitation-only events",
        "Immortal": "🌟 Maximum discounts, infinite flexibility, board of advisors input, global ambassador status",
    }
    return benefits.get(tier, benefits["Bronze"])


def predict_next_booking_cost(distance: float, segment: str, loyalty_score: float, booking_count: int, total_spent: float, surge_factor: float = 1.0) -> dict:
    """Predict cost for next booking based on current profile + history."""
    base_price = distance * 5
    surge_price = base_price * surge_factor
    segment_discount = get_discount_rate(segment, loyalty_score)
    history_discount = get_history_discount_rate(booking_count, total_spent)

    after_segment = surge_price * (1 - segment_discount)
    final_price = after_segment * (1 - history_discount)

    return {
        "base_price": round(base_price, 2),
        "surge_price": round(surge_price, 2),
        "segment_discount_rate": segment_discount,
        "history_discount_rate": history_discount,
        "predicted_cost": round(final_price, 2),
        "total_savings": round(surge_price - final_price, 2),
    }


def generate_smart_insight(segment: str, recommended_plan: str, booking_count: int = 0, total_spent: float = 0) -> str:
    tier = get_loyalty_tier(booking_count, total_spent)
    benefits = get_tier_benefits(tier)

    if segment == "Premium Traveler":
        return (
            f"🏆 You're a **Premium Traveler** at **{tier}** tier.\n\n"
            f"{benefits}\n\n"
            f"💡 **Tip:** Your {recommended_plan} gives you maximum savings on long-haul routes. "
            f"Consider booking multi-city itineraries to maximize your yearly allowance."
        )
    if segment == "Frequent Traveler":
        return (
            f"✈️ You're a **Frequent Traveler** at **{tier}** tier.\n\n"
            f"{benefits}\n\n"
            f"💡 **Tip:** With your {recommended_plan}, monthly bookings earn you extra loyalty points. "
            f"Book 3+ weeks ahead for the best Business class upgrade chances."
        )
    if segment == "Regular Traveler":
        return (
            f"🌟 You're a **Regular Traveler** at **{tier}** tier.\n\n"
            f"{benefits}\n\n"
            f"💡 **Tip:** Your Silver Flex plan saves 15% on every booking. "
            f"You're just {max(0, 6 - booking_count)} flights away from unlocking Gold perks!"
        )
    return (
        f"🌱 You're an **Occasional Traveler** at **{tier}** tier.\n\n"
        f"{benefits}\n\n"
        f"💡 **Tip:** Start with {recommended_plan} — no commitment, best flexibility. "
        f"Your first 3 bookings unlock Silver tier with free seat selection!"
    )

