# Airline Booking Redesign TODO

## Step 1: db/db_connection.py
- [x] Add `get_customer_profile(customer_id)` to fetch user's CSV data
- [x] Add `get_user_by_username(username)` helper

## Step 2: services/booking_service.py
- [x] Add realistic flight generation (airlines, times, durations)
- [x] Add origin/destination city lists
- [x] Add class-based pricing (Economy/Business/First)
- [x] Add date-based surge (weekend/holiday)

## Step 3: services/pricing_service.py
- [x] Keep existing discount/tier logic
- [x] Add `generate_luxury_insight()` for flight cards

## Step 4: app.py — COMPLETE REWRITE
- [x] Luxurious CSS theme (dark navy + gold accents)
- [x] Auto-run ML prediction on login using stored profile
- [x] Home page: welcome banner, profile card, stats, deals, "Book Flight" CTA
- [x] Book Flight page: origin/destination search, flight cards with ML pricing
- [x] My Trips page: booking history with download
- [x] Deals page: loyalty progress, insights, feature importance
- [x] Remove manual Prediction page
- [x] Better sidebar navigation

## Step 5: Test & Restart
- [ ] Syntax check all files
- [ ] Restart Streamlit server
- [ ] Verify demo accounts work

