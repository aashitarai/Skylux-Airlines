import io
import os
from datetime import datetime, timedelta

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from db.db_connection import (
    create_booking, create_tables, fetch_all_bookings, fetch_all_predictions,
    fetch_all_users, fetch_user_bookings, get_customer_profile, get_user_booking_stats,
    insert_user, save_prediction, verify_user_password,
)
from model.train_model import train_and_save_model
from services.boarding_pass import generate_boarding_pass
from services.booking_service import CITIES, CLASS_NAMES, generate_flight_options
from services.chatbot_service import chat_with_luna, get_luna_greeting
from services.prediction_service import predict
from services.pricing_service import generate_smart_insight, get_loyalty_tier, get_plan_description, get_tier_benefits, get_tier_progress
from services.weather_service import get_weather_for_city

load_dotenv()

LUXURY_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700&family=Inter:wght@300;400;600&display=swap');
html,body,[class*="css"]{font-family:'Inter',sans-serif}
h1,h2,h3,h4{font-family:'Playfair Display',serif!important}
.stApp{background:linear-gradient(135deg,#0a0f1a 0%,#121929 50%,#0a0f1a 100%)}
.block-container{padding-top:1.5rem;padding-bottom:2rem;max-width:1200px}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#121929 0%,#0a0f1a 100%)!important;border-right:1px solid rgba(212,175,55,0.12)}
.stButton>button{background:linear-gradient(135deg,#d4af37 0%,#c9a227 50%,#b8941d 100%)!important;color:#0a0f1a!important;border:none!important;border-radius:10px!important;padding:.6rem 1.8rem!important;font-weight:600!important;box-shadow:0 4px 18px rgba(212,175,55,.3)!important}
.stButton>button:hover{transform:translateY(-2px)!important;box-shadow:0 8px 28px rgba(212,175,55,.45)!important}
.lux-card{background:linear-gradient(145deg,rgba(30,41,59,.85) 0%,rgba(15,23,42,.92) 100%);border:1px solid rgba(212,175,55,.18);border-radius:18px;padding:1.4rem;margin-bottom:1rem;backdrop-filter:blur(12px);box-shadow:0 8px 32px rgba(0,0,0,.35);transition:all .3s ease}
.lux-card:hover{border-color:rgba(212,175,55,.4);box-shadow:0 14px 45px rgba(0,0,0,.45)}
.gold-text{color:#d4af37!important;font-weight:600}
.dim-text{color:#94a3b8!important}
.metric-card{background:linear-gradient(145deg,rgba(30,41,59,.7) 0%,rgba(15,23,42,.85) 100%);border:1px solid rgba(212,175,55,.1);border-radius:14px;padding:1.1rem;text-align:center;backdrop-filter:blur(10px)}
.metric-value{font-family:'Playfair Display',serif;font-size:2.2rem;color:#d4af37;font-weight:700}
.metric-label{color:#94a3b8;font-size:.8rem;text-transform:uppercase;letter-spacing:1.5px;margin-top:.3rem}
.flight-card{background:linear-gradient(145deg,rgba(30,41,59,.8) 0%,rgba(15,23,42,.9) 100%);border:1px solid rgba(212,175,55,.12);border-radius:16px;padding:1.2rem;margin-bottom:.9rem;transition:all .3s ease}
.flight-card:hover{border-color:rgba(212,175,55,.35);transform:translateX(5px)}
.flight-card.best{border:2px solid #d4af37;background:linear-gradient(145deg,rgba(212,175,55,.06) 0%,rgba(15,23,42,.9) 100%);position:relative}
.hero-banner{background:linear-gradient(135deg,rgba(212,175,55,.08) 0%,rgba(15,23,42,.85) 50%,rgba(212,175,55,.04) 100%);border:1px solid rgba(212,175,55,.2);border-radius:22px;padding:2.2rem;text-align:center;margin-bottom:1.8rem;backdrop-filter:blur(12px)}
.hero-title{font-family:'Playfair Display',serif;font-size:2.6rem;color:#f8fafc;margin-bottom:.4rem}
.hero-subtitle{color:#94a3b8;font-size:1.05rem;font-weight:300}
.gold-divider{height:1px;background:linear-gradient(90deg,transparent 0%,#d4af37 50%,transparent 100%);margin:1.5rem 0}
[data-testid="stSelectbox"]>div>div,[data-testid="stNumberInput"]>div>div,[data-testid="stDateInput"]>div>div{background:rgba(30,41,59,.8)!important;border-color:rgba(212,175,55,.2)!important;color:#e2e8f0!important}
.stProgress>div>div{background:linear-gradient(90deg,#d4af37 0%,#c9a227 100%)!important}
::-webkit-scrollbar{width:8px}::-webkit-scrollbar-track{background:#0a0f1a}::-webkit-scrollbar-thumb{background:#d4af37;border-radius:4px}
.stTabs [data-baseweb="tab-list"]{background:transparent!important;border-bottom:1px solid rgba(212,175,55,.2)!important}
.stTabs [data-baseweb="tab"]{color:#94a3b8!important}.stTabs [data-baseweb="tab"][aria-selected="true"]{color:#d4af37!important;border-bottom-color:#d4af37!important}
.stAlert{background:rgba(30,41,59,.8)!important;border:1px solid rgba(212,175,55,.2)!important;border-radius:12px!important}
[data-testid="stForm"] button{width:100%!important;background:linear-gradient(135deg,#d4af37 0%,#c9a227 100%)!important;color:#0a0f1a!important;font-weight:700!important;font-size:1.1rem!important;padding:.8rem!important;border-radius:10px!important}
.chat-bubble-user{background:linear-gradient(135deg,#d4af37 0%,#c9a227 100%);color:#0a0f1a;padding:.8rem 1.2rem;border-radius:14px 14px 2px 14px;margin:.5rem 0 .5rem auto;max-width:80%;font-size:.9rem}
.chat-bubble-bot{background:rgba(30,41,59,.9);border:1px solid rgba(212,175,55,.2);color:#e2e8f0;padding:.8rem 1.2rem;border-radius:14px 14px 14px 2px;margin:.5rem auto .5rem 0;max-width:80%;font-size:.9rem}
.tier-bronze{background:rgba(205,127,50,.2);color:#cd7f32;border:1px solid rgba(205,127,50,.4)}
.tier-silver{background:rgba(192,192,192,.2);color:#c0c0c0;border:1px solid rgba(192,192,192,.4)}
.tier-gold{background:rgba(212,175,55,.2);color:#d4af37;border:1px solid rgba(212,175,55,.4)}
.tier-platinum{background:rgba(229,228,226,.2);color:#e5e4e2;border:1px solid rgba(229,228,226,.4)}
.tier-diamond{background:rgba(185,242,255,.2);color:#b9f2ff;border:1px solid rgba(185,242,255,.4)}
.tier-elite{background:rgba(147,112,219,.2);color:#9370db;border:1px solid rgba(147,112,219,.4)}
.tier-royal{background:rgba(255,215,0,.2);color:#ffd700;border:1px solid rgba(255,215,0,.4)}
.tier-legend{background:rgba(255,69,0,.2);color:#ff4500;border:1px solid rgba(255,69,0,.4)}
.tier-immortal{background:rgba(0,255,255,.2);color:#00ffff;border:1px solid rgba(0,255,255,.4)}
.tier-badge{display:inline-block;padding:.25rem .9rem;border-radius:20px;font-size:.75rem;font-weight:600;letter-spacing:1px;text-transform:uppercase}
</style>
"""


def init_session():
    defaults = {
        "logged_in": False, "user": None, "profile": None, "prediction": None,
        "flight_results": None, "selected_flight": None, "nav": "🏠 Home",
        "chat_messages": [{"role": "assistant", "content": get_luna_greeting()}],
        "booking_confirmed": False, "last_booking": None, "show_ticket": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


DEMO_ACCOUNTS = [
    {"username": "CUST00002", "password": "flyer123", "label": "🚀 CUST00002", "style": "Premium Business Flyer", "desc": "Age 25 | Long-distance (~1055 km) | High spend $84 | 5 trips/yr"},
    {"username": "CUST00038", "password": "commuter456", "label": "🚇 CUST00038", "style": "Budget Regional Commuter", "desc": "Age 33 | Short-distance (~395 km) | Low spend $32 | 5 trips/yr"},
    {"username": "CUST00022", "password": "miles789", "label": "✈️ CUST00022", "style": "Mid-range Frequent Flyer", "desc": "Age 37 | Medium-distance (~751 km) | Avg spend $90 | 5 trips/yr"},
    {"username": "CUST01469", "password": "luxury000", "label": "👑 CUST01469", "style": "Luxury Occasional Traveler", "desc": "Age 17 | Ultra-long (~1737 km) | Very high spend $208 | 1 trip/yr"},
]


def _quick_login(username: str, password: str):
    user = verify_user_password(username=username, password=password)
    if user:
        st.session_state.logged_in = True
        st.session_state.user = user
        _load_user_profile()
        st.rerun()
    else:
        st.error("Quick login failed.")


def _load_user_profile():
    username = st.session_state.user.get("username", "")
    profile = get_customer_profile(username)
    if profile:
        st.session_state.profile = profile
        features = {
            "age": float(profile["age"]), "avg_flight_distance": float(profile["avg_flight_distance"]),
            "avg_departure_delay": float(profile["avg_departure_delay"]), "avg_arrival_delay": float(profile["avg_arrival_delay"]),
            "avg_service_score": float(profile["avg_service_score"]), "avg_spending": float(profile["avg_spending"]),
            "loyalty_score": float(profile["loyalty_score"]), "recency_days": float(profile["recency_days"]),
        }
        try:
            result = predict(features)
            st.session_state.prediction = result
            save_prediction(user_id=st.session_state.user["id"], predicted_travel_frequency=result["predicted_travel_frequency"],
                           customer_segment=result["customer_segment"], recommended_plan=result["recommended_plan"])
        except Exception:
            st.session_state.prediction = None
    else:
        st.session_state.profile = None
        st.session_state.prediction = None


def _tier_class(tier: str) -> str:
    return {"Bronze":"tier-bronze","Silver":"tier-silver","Gold":"tier-gold","Platinum":"tier-platinum",
            "Diamond":"tier-diamond","Elite":"tier-elite","Royal":"tier-royal","Legend":"tier-legend","Immortal":"tier-immortal"}.get(tier,"tier-bronze")


# ─── AUTH ──────────────────────────────────────────────────────────────────
def auth_page():
    st.markdown('<div class="hero-banner"><div class="hero-title">✈️ SkyLux Airlines</div><div class="hero-subtitle">Where Every Journey is Tailored to You</div>', unsafe_allow_html=True)
    st.markdown("### 👤 Guest Access — One-Click Login")
    st.caption("Real customer profiles. Booking history pre-loaded.")
    cols = st.columns(4)
    for idx, demo in enumerate(DEMO_ACCOUNTS):
        with cols[idx]:
            with st.container(border=True):
                st.markdown(f"**{demo['label']}**")
                st.caption(f"*{demo['style']}*")
                st.caption(demo['desc'])
                if st.button("🚀 Log In", key=f"demo_{demo['username']}"):
                    _quick_login(demo["username"], demo["password"])
    st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)
    tab_login, tab_signup = st.tabs(["🔐 Existing Member Login", "📝 New Member Signup"])
    with tab_signup:
        with st.form("signup_form"):
            u = st.text_input("Choose Username")
            p = st.text_input("Create Password", type="password")
            if st.form_submit_button("Create Account"):
                if not u or not p: st.error("Both fields required.")
                elif len(p) < 6: st.error("Password must be 6+ characters.")
                elif insert_user(username=u.strip(), password=p): st.success("Account created. Please log in.")
                else: st.error("Username already exists.")
    with tab_login:
        with st.form("login_form"):
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")
            if st.form_submit_button("Login"):
                user = verify_user_password(username=u.strip(), password=p)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user = user
                    _load_user_profile()
                    st.rerun()
                else:
                    st.error("Invalid credentials.")


# ─── HOME ──────────────────────────────────────────────────────────────────
def home_page():
    user = st.session_state.user
    profile = st.session_state.profile
    prediction = st.session_state.prediction

    st.markdown(f'<div class="hero-banner"><div class="hero-title">Welcome back, {user["username"]}</div>', unsafe_allow_html=True)
    if prediction:
        st.markdown(f'<div class="hero-subtitle">Recognized as <span class="gold-text">{prediction["customer_segment"]}</span> · {prediction["recommended_plan"]}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    stats = get_user_booking_stats(user["id"])
    bc = stats.get("booking_count", 0) or 0
    ts = stats.get("total_spent", 0) or 0
    tier = get_loyalty_tier(bc, ts)

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(f'<div class="metric-card"><div class="metric-value">{int(bc)}</div><div class="metric-label">Flights Taken</div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="metric-card"><div class="metric-value">${ts:,.0f}</div><div class="metric-label">Total Spent</div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="metric-card"><div class="metric-value">{tier}</div><div class="metric-label">Loyalty Tier</div>', unsafe_allow_html=True)
    if profile:
        c4.markdown(f'<div class="metric-card"><div class="metric-value">{profile.get("loyalty_score",0):.0f}</div><div class="metric-label">Loyalty Score</div>', unsafe_allow_html=True)

    st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

    _, cta, _ = st.columns([1, 2, 1])
    with cta:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("✈️ Book Your Next Flight", use_container_width=True):
            st.session_state.nav = "✈️ Book Flight"
            st.rerun()

    st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1, 1])
    with col_left:
        st.markdown("<h3>🎯 Your Travel Profile</h3>", unsafe_allow_html=True)
        if prediction and profile:
            st.markdown(f'<div class="lux-card"><p><span class="gold-text">Segment:</span> {prediction["customer_segment"]}</p><p><span class="gold-text">Plan:</span> {prediction["recommended_plan"]}</p><p><span class="gold-text">Avg Distance:</span> {profile["avg_flight_distance"]:.0f} km</p><p><span class="gold-text">Avg Spend:</span> ${profile["avg_spending"]:.2f}</p><p><span class="gold-text">Frequency:</span> {profile["travel_frequency"]:.0f} trips/yr</p></div>', unsafe_allow_html=True)
        else:
            st.info("Complete your first booking to unlock personalized insights.")

    with col_right:
        st.markdown("<h3>🏆 Tier Progress</h3>", unsafe_allow_html=True)
        prog = get_tier_progress(bc, ts)
        if prog["next_tier"] != "Max":
            st.markdown(f'<div class="lux-card"><p>Current: <span class="gold-text">{tier}</span></p><p>Next: <span class="gold-text">{prog["next_tier"]}</span></p><p>{prog["bookings_needed"]} more flights · ${prog["spent_needed"]:,.0f} more needed</p></div>', unsafe_allow_html=True)
            pct = min(1.0, bc / max(1, prog["bookings_needed"] + bc))
            st.progress(pct, text=f"Progress to {prog['next_tier']}")
        else:
            st.markdown(f'<div class="lux-card"><p style="text-align:center;font-size:1.2rem;">👑 Highest tier: <span class="gold-text">Immortal</span></p></div>', unsafe_allow_html=True)

    if prediction:
        st.markdown("<h3>💡 Insight</h3>", unsafe_allow_html=True)
        st.info(generate_smart_insight(prediction["customer_segment"], prediction["recommended_plan"], booking_count=bc, total_spent=ts))


# ─── BOOK FLIGHT ───────────────────────────────────────────────────────────
def book_flight_page():
    st.markdown('<div class="hero-banner"><div class="hero-title">✈️ Find Your Perfect Flight</div><div class="hero-subtitle">AI-personalized pricing on routes worldwide</div>', unsafe_allow_html=True)

    # Ticket Modal overlay
    if st.session_state.show_ticket and st.session_state.last_booking:
        _show_ticket_modal()

    user = st.session_state.user
    profile = st.session_state.profile
    prediction = st.session_state.prediction

    with st.form("flight_search"):
        c1, c2 = st.columns(2)
        with c1: origin = st.selectbox("From", CITIES, index=CITIES.index("New York"))
        with c2: destination = st.selectbox("To", CITIES, index=CITIES.index("London"))
        c3, c4, c5 = st.columns(3)
        with c3: depart_date = st.date_input("Departure", min_value=datetime.today(), value=datetime.today() + timedelta(days=7))
        with c4: travel_class = st.selectbox("Class", CLASS_NAMES, index=0)
        with c5: passengers = st.number_input("Passengers", min_value=1, max_value=10, value=1)
        search = st.form_submit_button("🔍 Search Flights")

    if search:
        if origin == destination:
            st.error("Origin and destination must be different.")
            return
        segment = prediction["customer_segment"] if prediction else "Occasional Traveler"
        ls = profile["loyalty_score"] if profile else 50.0
        stats = get_user_booking_stats(user["id"])
        bc = stats.get("booking_count", 0) or 0
        ts = stats.get("total_spent", 0) or 0
        with st.spinner("Finding best flights for you..."):
            opts = generate_flight_options(origin, destination, datetime.combine(depart_date, datetime.min.time()),
                                           travel_class, int(passengers), segment, float(ls), int(bc), float(ts))
        st.session_state.flight_results = opts

    if st.session_state.flight_results:
        opts = st.session_state.flight_results
        st.markdown(f"<h3>🛫 {len(opts)} Flights Found</h3>", unsafe_allow_html=True)
        for opt in opts:
            _render_flight_card(opt)


def _render_flight_card(opt):
    dep_t = opt["departure_time"].strftime("%H:%M")
    arr_t = opt["arrival_time"].strftime("%H:%M")
    dep_d = opt["departure_time"].strftime("%a, %b %d")
    best_cls = "flight-card best" if opt["is_best"] else "flight-card"

    ca, cb, cc = st.columns([3, 2, 2])
    with ca:
        st.markdown(f'<div class="{best_cls}"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.5rem;"><span style="font-size:1.1rem;font-weight:700;color:#f8fafc;">{opt["airline"]} {opt["flight_number"]}</span><span style="font-size:.75rem;color:#d4af37;">{opt["airline_badge"]}</span></div><div style="display:flex;align-items:center;gap:1rem;margin:.8rem 0;"><div style="text-align:center;"><div style="font-size:1.4rem;font-weight:700;color:#f8fafc;">{dep_t}</div><div style="font-size:.8rem;color:#94a3b8;">{opt["origin"]}</div><div style="flex:1;text-align:center;"><div style="font-size:.75rem;color:#64748b;">{opt["duration_str"]}</div><div style="border-bottom:2px solid #d4af37;margin:4px 0;"></div><div style="font-size:.7rem;color:#64748b;">{opt["distance_km"]:.0f} km</div><div style="text-align:center;"><div style="font-size:1.4rem;font-weight:700;color:#f8fafc;">{arr_t}</div><div style="font-size:.8rem;color:#94a3b8;">{opt["destination"]}</div></div><div style="font-size:.8rem;color:#94a3b8;">{dep_d} · {opt["class_badge"]} {opt["travel_class"]} · {opt["passengers"]} pax</div>', unsafe_allow_html=True)
    with cb:
        st.markdown(f'<div class="lux-card" style="text-align:center;"><div style="font-size:.8rem;color:#94a3b8;text-transform:uppercase;letter-spacing:1px;">Per Person</div><div style="font-size:1.8rem;font-weight:700;color:#f8fafc;">${opt["per_passenger"]:,.2f}</div><div style="font-size:.75rem;color:#64748b;text-decoration:line-through;">${opt["base_price"]:,.2f}</div>', unsafe_allow_html=True)
    with cc:
        sav = f'<span style="color:#22c55e;font-weight:600;">💰 Save ${opt["discount_amount"]:,.2f}</span>' if opt["discount_amount"] > 0 else ''
        st.markdown(f'<div class="lux-card" style="text-align:center;"><div style="font-size:.8rem;color:#94a3b8;text-transform:uppercase;letter-spacing:1px;">Total</div><div style="font-size:2rem;font-weight:700;color:#d4af37;">${opt["total_price"]:,.2f}</div><div style="margin-top:.5rem;">{sav}</div>', unsafe_allow_html=True)
        if st.button("Select & Book", key=f"sel_{opt['id']}"):
            st.session_state.selected_flight = opt
            st.session_state.show_confirm = True
            st.rerun()

    if st.session_state.get("show_confirm") and st.session_state.selected_flight and st.session_state.selected_flight["id"] == opt["id"]:
        with st.container(border=True):
            st.markdown("### 🎫 Confirm Your Booking")
            f = st.session_state.selected_flight
            st.markdown(f'<div class="lux-card"><p><strong>{f["airline"]} {f["flight_number"]}</strong></p><p>{f["origin"]} → {f["destination"]}</p><p>Departs: {f["departure_time"].strftime("%a, %b %d at %H:%M")}</p><p>Arrives: {f["arrival_time"].strftime("%a, %b %d at %H:%M")}</p><p>Seat: <span class="gold-text">{f["seat"]}</span> · Class: {f["travel_class"]}</p><p>Meal: {f["meal"]}</p><p>Baggage: {f["baggage"]}</p><p style="font-size:1.4rem;color:#d4af37;font-weight:700;">Total: ${f["total_price"]:,.2f}</p></div>', unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            with c1:
                if st.button("✅ Confirm & Pay", key=f"conf_{f['id']}", use_container_width=True):
                    _do_booking(f)
                    st.session_state.show_confirm = False
                    st.rerun()
            with c2:
                if st.button("❌ Cancel", key=f"canc_{f['id']}", use_container_width=True):
                    st.session_state.show_confirm = False
                    st.rerun()


def _do_booking(opt):
    user = st.session_state.user
    pred = st.session_state.prediction
    plan = pred["recommended_plan"] if pred else "Basic Pay-As-You-Fly"

    create_booking(
        user_id=user["id"], flight_distance=opt["distance_km"], price_paid=opt["total_price"], plan_used=plan,
        flight_number=opt["flight_number"], airline=opt["airline"], aircraft=opt["aircraft"],
        origin=opt["origin"], destination=opt["destination"],
        origin_terminal=opt["origin_terminal"], destination_terminal=opt["destination_terminal"],
        origin_gate=opt["origin_gate"], destination_gate=opt["destination_gate"],
        seat=opt["seat"], travel_class=opt["travel_class"], passengers=opt["passengers"],
        departure_time=opt["departure_time"], arrival_time=opt["arrival_time"], status="CONFIRMED",
    )
    st.session_state.last_booking = opt
    st.session_state.booking_confirmed = True
    st.session_state.show_ticket = True
    st.session_state.flight_results = None


def _show_ticket_modal():
    opt = st.session_state.last_booking
    if not opt:
        return

    @st.dialog("🎫 Your Booking Confirmation", width="large")
    def ticket_dialog():
        st.markdown(f'<div style="text-align:center;"><div style="font-size:3rem;">✅</div><h2 style="color:#22c55e;">Booking Confirmed!</h2><p style="color:#94a3b8;">Your flight is ready for takeoff</p></div>', unsafe_allow_html=True)

        dep = opt["departure_time"].strftime("%a, %b %d · %H:%M")
        arr = opt["arrival_time"].strftime("%a, %b %d · %H:%M")
        st.markdown(f"""
        <div class="lux-card">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem;">
                <div style="font-size:1.3rem;font-weight:700;color:#f8fafc;">{opt["airline"]} {opt["flight_number"]}</div>
                <span class="tier-badge tier-gold">{opt["travel_class"]}</span>
            </div>
            <div style="display:flex;justify-content:space-between;margin:1rem 0;">
                <div><div style="font-size:1.6rem;font-weight:700;color:#f8fafc;">{opt["origin"]}</div><div style="color:#94a3b8;">{dep}</div><div style="color:#d4af37;">Gate {opt["origin_gate"]} · {opt["origin_terminal"]}</div></div>
                <div style="text-align:center;color:#d4af37;font-size:1.5rem;">✈</div>
                <div style="text-align:right;"><div style="font-size:1.6rem;font-weight:700;color:#f8fafc;">{opt["destination"]}</div><div style="color:#94a3b8;">{arr}</div><div style="color:#d4af37;">Gate {opt["destination_gate"]} · {opt["destination_terminal"]}</div></div>
            </div>
            <div style="display:flex;justify-content:space-between;margin-top:1rem;">
                <div><div style="color:#94a3b8;font-size:.8rem;">SEAT</div><div style="font-size:1.4rem;font-weight:700;color:#d4af37;">{opt["seat"]}</div></div>
                <div><div style="color:#94a3b8;font-size:.8rem;">AIRCRAFT</div><div style="font-size:1rem;color:#f8fafc;">{opt["aircraft"]}</div></div>
                <div><div style="color:#94a3b8;font-size:.8rem;">MEAL</div><div style="font-size:1rem;color:#f8fafc;">{opt["meal"]}</div></div>
                <div><div style="color:#94a3b8;font-size:.8rem;">BAGGAGE</div><div style="font-size:.9rem;color:#f8fafc;">{opt["baggage"]}</div></div>
            </div>
            <div style="margin-top:1rem;text-align:right;font-size:1.6rem;font-weight:700;color:#d4af37;">${opt["total_price"]:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)

        # Weather at destination
        weather = get_weather_for_city(opt["destination"], opt["arrival_time"])
        st.markdown(f"""
        <div class="lux-card">
            <div style="display:flex;align-items:center;gap:1rem;">
                <div style="font-size:2.5rem;">🌤️</div>
                <div>
                    <div style="font-size:1.1rem;font-weight:600;color:#f8fafc;">Weather in {weather["city"]}</div>
                    <div style="color:#94a3b8;">{weather["condition"]} · {weather["temperature_c"]}°C / {weather["temperature_f"]}°F · Humidity {weather["humidity"]}%</div>
                    <div style="color:#d4af37;font-size:.9rem;margin-top:.3rem;">👜 {weather["packing_tip"]}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Download boarding pass
        bp = generate_boarding_pass(
            passenger_name=st.session_state.user["username"],
            flight_number=opt["flight_number"],
            airline=opt["airline"],
            origin=opt["origin"],
            destination=opt["destination"],
            departure_time=opt["departure_time"],
            arrival_time=opt["arrival_time"],
            seat=opt["seat"],
            travel_class=opt["travel_class"],
            gate=opt["origin_gate"],
            terminal=opt["origin_terminal"],
            distance_km=opt["distance_km"],
        )
        c1, c2 = st.columns(2)
        with c1:
            st.download_button("📥 Download Boarding Pass (PDF)", data=bp, file_name=f"SKYLUX_{opt['flight_number']}_{opt['seat']}.pdf", mime="application/pdf", use_container_width=True)
        with c2:
            if st.button("🎉 Done — Back to Flights", use_container_width=True):
                st.session_state.show_ticket = False
                st.session_state.last_booking = None
                st.rerun()

    ticket_dialog()


# ─── MY TRIPS ──────────────────────────────────────────────────────────────
def my_trips_page():
    st.markdown('<div class="hero-banner"><div class="hero-title">🌍 Your Journeys</div><div class="hero-subtitle">Every flight tells a story</div>', unsafe_allow_html=True)
    bookings = pd.DataFrame(fetch_user_bookings(st.session_state.user["id"]))
    if bookings.empty:
        st.info("No flights yet. Go to **Book Flight**!")
        return
    stats = get_user_booking_stats(st.session_state.user["id"])
    total, count, avg = stats.get("total_spent",0) or 0, stats.get("booking_count",0) or 0, stats.get("avg_price",0) or 0
    c1, c2, c3 = st.columns(3)
    c1.markdown(f'<div class="metric-card"><div class="metric-value">{int(count)}</div><div class="metric-label">Total Flights</div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="metric-card"><div class="metric-value">${total:,.0f}</div><div class="metric-label">Lifetime Spend</div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="metric-card"><div class="metric-value">${avg:,.0f}</div><div class="metric-label">Avg per Flight</div>', unsafe_allow_html=True)
    st.markdown("<div class='gold-divider'></div>", unsafe_allow_html=True)

    # Clean table display
    display_bk = bookings.copy()
    display_bk["price_paid"] = display_bk["price_paid"].apply(lambda x: f"${x:,.2f}")
    display_bk["flight_distance"] = display_bk["flight_distance"].apply(lambda x: f"{x:,.0f} km")
    display_bk["plan_used"] = display_bk["plan_used"].astype(str)
    for col in ["departure_time", "arrival_time", "booking_date"]:
        if col in display_bk.columns:
            display_bk[col] = pd.to_datetime(display_bk[col]).dt.strftime("%Y-%m-%d %H:%M")
    col_order = ["id", "airline", "flight_number", "origin", "destination", "departure_time", "arrival_time", "seat", "travel_class", "price_paid", "status", "plan_used", "aircraft", "flight_distance"]
    display_bk = display_bk[[c for c in col_order if c in display_bk.columns]]
    st.dataframe(display_bk, use_container_width=True, hide_index=True)

    buf = io.StringIO()
    bookings.to_csv(buf, index=False)
    st.download_button("📥 Download Trip History", data=buf.getvalue().encode("utf-8"), file_name="skylux_trips.csv", mime="text/csv")


# ─── DEALS ─────────────────────────────────────────────────────────────────
def deals_page():
    st.markdown('<div class="hero-banner"><div class="hero-title">🎁 Exclusive Deals</div><div class="hero-subtitle">AI-powered offers, just for you</div>', unsafe_allow_html=True)
    user = st.session_state.user
    pred = st.session_state.prediction
    profile = st.session_state.profile
    stats = get_user_booking_stats(user["id"])
    bc, ts = stats.get("booking_count",0) or 0, stats.get("total_spent",0) or 0
    tier = get_loyalty_tier(bc, ts)
    benefits = get_tier_benefits(tier)

    st.markdown(f'<div style="text-align:center;margin:2rem 0;"><div style="font-size:.9rem;color:#94a3b8;text-transform:uppercase;letter-spacing:2px;">Your Tier</div><div style="font-family:\'Playfair Display\',serif;font-size:3rem;color:#d4af37;margin:.5rem 0;">{tier}</div><span class="tier-badge {_tier_class(tier)}">{tier} Member</span></div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("<h3>📊 Loyalty Progress</h3>", unsafe_allow_html=True)
        prog = get_tier_progress(bc, ts)
        if prog["next_tier"] != "Max":
            st.markdown(f'<div class="lux-card"><p>🎯 <span class="gold-text">{prog["bookings_needed"]}</span> flights to <span class="gold-text">{prog["next_tier"]}</span></p><p>💰 <span class="gold-text">${prog["spent_needed"]:,.0f}</span> more needed</p></div>', unsafe_allow_html=True)
            pct = min(1.0, bc / max(1, prog["bookings_needed"] + bc))
            st.progress(pct, text=f"To {prog['next_tier']}")
        else:
            st.markdown('<div class="lux-card" style="text-align:center;"><div style="font-size:3rem;">👑</div><p>Highest tier reached!</p><p class="gold-text">Enjoy Immortal-exclusive perks.</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown("<h3>🏅 Tier Benefits</h3>", unsafe_allow_html=True)
        st.markdown(f'<div class="lux-card"><p>{benefits}</p></div>', unsafe_allow_html=True)

    if pred:
        st.markdown("<h3>💡 Personalized Recommendation</h3>", unsafe_allow_html=True)
        st.info(generate_smart_insight(pred["customer_segment"], pred["recommended_plan"], booking_count=bc, total_spent=ts))


# ─── CHATBOT ───────────────────────────────────────────────────────────────
def chatbot_page():
    st.markdown('<div class="hero-banner"><div class="hero-title">💬 Luna — Your Travel Companion</div><div class="hero-subtitle">Ask anything about destinations, deals, or travel tips</div>', unsafe_allow_html=True)

    for msg in st.session_state.chat_messages:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-bubble-user">{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-bubble-bot">{msg["content"]}</div>', unsafe_allow_html=True)

    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_input("Type your message...", placeholder="Where should I go with $2000?")
        submitted = st.form_submit_button("Send")
        if submitted and user_input.strip():
            st.session_state.chat_messages.append({"role": "user", "content": user_input.strip()})
            with st.spinner("Luna is thinking..."):
                response = chat_with_luna(st.session_state.chat_messages)
            st.session_state.chat_messages.append({"role": "assistant", "content": response})
            st.rerun()

    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_messages = [{"role": "assistant", "content": get_luna_greeting()}]
        st.rerun()


# ─── ADMIN ─────────────────────────────────────────────────────────────────
def admin_page():
    st.markdown('<div class="hero-banner"><div class="hero-title">⚙️ Admin Panel</div>', unsafe_allow_html=True)
    t1, t2, t3 = st.tabs(["Users", "Predictions", "Bookings"])
    with t1:
        u = pd.DataFrame(fetch_all_users())
        st.dataframe(u, use_container_width=True)
        if not u.empty:
            b = io.StringIO(); u.to_csv(b, index=False)
            st.download_button("Download users", b.getvalue().encode("utf-8"), "users.csv", "text/csv")
    with t2:
        p = pd.DataFrame(fetch_all_predictions())
        st.dataframe(p, use_container_width=True)
        if not p.empty:
            b = io.StringIO(); p.to_csv(b, index=False)
            st.download_button("Download predictions", b.getvalue().encode("utf-8"), "predictions.csv", "text/csv")
    with t3:
        bk = pd.DataFrame(fetch_all_bookings())
        if not bk.empty:
            # Format for clean table display
            display_bk = bk.copy()
            display_bk["price_paid"] = display_bk["price_paid"].apply(lambda x: f"${x:,.2f}")
            display_bk["flight_distance"] = display_bk["flight_distance"].apply(lambda x: f"{x:,.0f} km")
            display_bk["plan_used"] = display_bk["plan_used"].astype(str)
            for col in ["departure_time", "arrival_time", "booking_date"]:
                if col in display_bk.columns:
                    display_bk[col] = pd.to_datetime(display_bk[col]).dt.strftime("%Y-%m-%d %H:%M")
            # Reorder columns for readability
            col_order = ["id", "username", "airline", "flight_number", "origin", "destination", "departure_time", "arrival_time", "seat", "travel_class", "price_paid", "status", "plan_used", "aircraft", "flight_distance"]
            display_bk = display_bk[[c for c in col_order if c in display_bk.columns]]
            st.dataframe(display_bk, use_container_width=True, hide_index=True)
            b = io.StringIO(); bk.to_csv(b, index=False)
            st.download_button("Download bookings", b.getvalue().encode("utf-8"), "bookings.csv", "text/csv")
        else:
            st.info("No bookings yet.")
    if st.button("🔄 Retrain ML Model"):
        with st.spinner("Retraining..."):
            try:
                mae = train_and_save_model()
                st.success(f"Model retrained. MAE: {mae:.4f}")
            except Exception as e:
                st.error(f"Failed: {e}")


# ─── SIDEBAR ───────────────────────────────────────────────────────────────
def render_sidebar():
    with st.sidebar:
        st.markdown('<div style="text-align:center;margin-bottom:1.5rem;"><div style="font-family:\'Playfair Display\',serif;font-size:1.6rem;color:#d4af37;">✈️ SkyLux</div><div style="font-size:.7rem;color:#94a3b8;letter-spacing:2px;text-transform:uppercase;">Premium Airlines</div>', unsafe_allow_html=True)
        st.markdown("<div style='height:1px;background:rgba(212,175,55,0.2);margin:1rem 0;'></div>", unsafe_allow_html=True)
        user = st.session_state.user
        st.markdown(f'<div style="text-align:center;margin-bottom:1rem;"><div style="font-size:.8rem;color:#94a3b8;">Logged in as</div><div style="font-weight:600;color:#f8fafc;">{user["username"]}</div>', unsafe_allow_html=True)
        pages = ["🏠 Home", "✈️ Book Flight", "🌍 My Trips", "🎁 Deals", "💬 Luna Chat", "⚙️ Admin"]
        cur = st.session_state.get("nav", "🏠 Home")
        choice = st.radio("Navigate", pages, index=pages.index(cur) if cur in pages else 0, label_visibility="collapsed")
        st.session_state.nav = choice
        st.markdown("<div style='height:1px;background:rgba(212,175,55,0.2);margin:1rem 0;'></div>", unsafe_allow_html=True)
        if st.button("🚪 Logout", use_container_width=True):
            for k in ["logged_in", "user", "profile", "prediction", "flight_results", "selected_flight", "show_confirm", "show_ticket", "last_booking", "booking_confirmed"]:
                st.session_state[k] = None if k != "logged_in" else False
            st.session_state.nav = "🏠 Home"
            st.session_state.chat_messages = [{"role": "assistant", "content": get_luna_greeting()}]
            st.rerun()


# ─── MAIN ──────────────────────────────────────────────────────────────────
def main():
    st.set_page_config(page_title="SkyLux Airlines", layout="wide", page_icon="✈️")
    create_tables()
    init_session()
    st.markdown(LUXURY_CSS, unsafe_allow_html=True)

    if not st.session_state.logged_in:
        auth_page()
        return

    render_sidebar()
    nav = st.session_state.get("nav", "🏠 Home")
    if nav == "🏠 Home": home_page()
    elif nav == "✈️ Book Flight": book_flight_page()
    elif nav == "🌍 My Trips": my_trips_page()
    elif nav == "🎁 Deals": deals_page()
    elif nav == "💬 Luna Chat": chatbot_page()
    else: admin_page()


if __name__ == "__main__":
    main()
