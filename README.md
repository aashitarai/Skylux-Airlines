# ✈️ SkyLux Airlines

**AI-Powered Airline Booking & Travel Prediction System**

A luxury-designed flight booking platform with machine learning-driven personalization, intelligent pricing, and seamless user experience. Book flights, track loyalty tiers, receive AI-powered travel recommendations, and download boarding passes—all in one elegant interface.

---

## 🎯 What Makes SkyLux Special

### Key Features

- **🤖 ML-Powered Personalization** — Predicts customer segment, travel frequency, and optimal plans based on historical behavior
- **💰 Dynamic Smart Pricing** — AI-driven pricing with surge calculations, loyalty discounts, and plan-based offers
- **🏆 9-Tier Loyalty System** — Bronze → Silver → Gold → Platinum → Diamond → Elite → Royal → Legend → Immortal
- **✈️ Real Flight Generation** — Realistic flight options with multiple airlines, aircraft types, gates, and meal services
- **💬 Luna Chatbot** — AI travel companion powered by OpenRouter for destination tips and deal discovery
- **🎫 Instant Boarding Passes** — PDF generation with flight details, seat assignments, and weather insights
- **🌦️ Destination Weather** — Real-time forecasts and packing recommendations
- **📊 Admin Analytics** — Track users, predictions, and booking metrics with CSV exports
- **🎨 Luxury UI** — Dark navy + gold theme with smooth animations and responsive design

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+**
- **MySQL 5.7+**
- **OpenRouter API Key** (for chatbot; [get one here](https://openrouter.ai))

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/aashitarai/Skylux-Airlines.git
   cd Skylux-Airlines/psdl_mini/airline_project
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` with your credentials:
   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=airline_db
   OPENROUTER_API_KEY=your_openrouter_api_key
   ```

4. **Initialize database:**
   ```bash
   mysql -u root -p < db/init_db.sql
   ```
   
   Or create manually:
   ```sql
   CREATE DATABASE airline_db;
   ```

5. **Seed data & train model:**
   ```bash
   python db/init_db.py          # Create tables
   python db/seed_real_users.py   # Load customer profiles (from CSV)
   python model/train_model.py    # Train ML model
   ```

6. **Run the application:**
   ```bash
   streamlit run app.py
   ```

   Open your browser to `http://localhost:8501`

---

## 📱 Frontend Overview

### 🔐 **Authentication & Demo Accounts**
![Login Page](https://img.shields.io/badge/Feature-Authentication-gold)

One-click guest access with pre-loaded demo accounts:
- **🚀 CUST00002** — Premium Business Flyer (Long-distance, High spend)
- **🚇 CUST00038** — Budget Regional Commuter (Short-distance, Low spend)
- **✈️ CUST00022** — Mid-range Frequent Flyer (Medium-distance, Regular spend)
- **👑 CUST01469** — Luxury Occasional Traveler (Ultra-long routes, Premium spend)

Or create your own account with instant registration.

---

### 🏠 **Home Dashboard**

Your personalized landing page displays:
- **Welcome banner** with customer segment & recommended plan
- **Loyalty metrics** — Flights taken, total spent, tier, loyalty score
- **Travel profile** — ML-predicted segment and plan recommendation
- **Tier progress bar** — Visual path to next loyalty level
- **Smart insights** — Personalized recommendations based on behavior

*Luxury dark navy background with gold accents, Playfair Display typography, smooth animations*

---

### ✈️ **Flight Search & Booking**

#### Search Interface
```
From: [New York ▼]    To: [London ▼]
Departure: [Date]     Class: [Economy ▼]     Passengers: [1]
🔍 Search Flights
```

#### Flight Results Display
Each flight card shows:
- **Airline & Flight Number** — e.g., "United Airlines UA456"
- **Departure/Arrival Times** — With gate, terminal, duration
- **Per-person & Total Pricing** — Transparent breakdown
- **Savings Badge** — Shows loyalty discounts (green highlight)
- **"Best Deal" Badge** — Highlights optimal option based on ML

#### Pricing Calculation
```
Base Price = distance × $5
+ Surge (weekends/holidays 20-30%)
+ Class Multiplier (Economy: 1x, Business: 2x, First: 3.5x)
- Loyalty Discount (5-30% based on tier)
- Plan Discount (Basic, Standard, Premium tiers)
= Final Price per Passenger
```

#### Booking Confirmation
Modal overlay with flight summary and secure "Confirm & Pay" button.

---

### 🎫 **Booking Confirmation Modal**

After successful booking:
- ✅ Confirmation message with flight details
- **Flight Info Card** — Airline, flight number, departure/arrival, seat, aircraft, meal, baggage
- **Weather Card** — Real-time destination forecast with packing tips
- **Download Boarding Pass** — PDF with barcode, seat map, flight details
- **"Done" Button** — Return to flight search

---

### 🌍 **My Trips**

Comprehensive trip history displaying:
- **Summary Stats** — Total flights, lifetime spend, average price
- **Interactive Table** — Sortable/filterable booking records with columns:
  - Airline, Flight #, Route, Date/Time, Seat, Class, Price, Status, Plan Used
- **Download CSV** — Export full trip history for records

*All timestamps formatted consistently, prices properly formatted with currency*

---

### 🎁 **Deals & Loyalty**

#### Tier Progress Tracker
Visual representation of your journey through 9 loyalty tiers:
- **Current Tier** — Displayed prominently in gold
- **Next Tier** — Goal tier with flight count needed
- **Progress Bar** — Visual percentage to next level

#### Tier Benefits
Dynamic benefit description based on current tier:
- **Bronze/Silver** — Standard baggage, lounge access coming
- **Gold/Platinum** — Priority boarding, free upgrades, lounge access
- **Diamond+** — Concierge service, premium meals, seat selection
- **Immortal** — All benefits + exclusive perks

#### Personalized Recommendations
AI-generated insights based on:
- Customer segment classification
- Recommended plan tier
- Booking frequency
- Average spend

---

### 💬 **Luna Chat Assistant**

Interactive chatbot for travel planning:
- **Greetings** — Warm welcome on first load
- **Multi-turn Conversation** — Full chat history preserved
- **Questions Handled**:
  - "Where should I go with $2000?"
  - "What's the weather in Paris?"
  - "Best time to visit Tokyo?"
  - "Flight deals from New York?"
- **AI Responses** — Powered by OpenRouter (Claude/GPT models)
- **Clear Chat** — Reset conversation history

*Chat bubbles styled with gold user messages, dark assistant responses*

---

### ⚙️ **Admin Panel**

Three-tab admin interface:

**Tab 1: Users**
- All registered user accounts
- Username, account creation date, status
- Download CSV export

**Tab 2: Predictions**
- ML model predictions for each user
- Customer segment classification
- Travel frequency predictions
- Recommended plan assignments
- Download CSV export

**Tab 3: Bookings**
- Complete booking ledger
- Booking ID, user, flight details, price paid, status
- Plan utilization tracking
- Download CSV export

**Model Retraining Button**
```
🔄 Retrain ML Model
→ Uses latest booking data
→ Displays updated MAE (Mean Absolute Error)
```

---

## 🏗️ Project Architecture

```
psdl_mini/airline_project/
├── app.py                          # Main Streamlit application (575 lines)
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment template
│
├── db/
│   ├── db_connection.py           # MySQL queries & CRUD operations
│   ├── init_db.py                 # Database initialization
│   ├── seed_real_users.py         # Load customer profiles from CSV
│   ├── seed_dummy_users.py        # Generate synthetic test data
│   └── migrate_plans.py           # Loyalty plan migrations
│
├── model/
│   ├── train_model.py             # sklearn RandomForest trainer
│   └── model.pkl                  # Serialized ML model (1.7 MB)
│
├── services/
│   ├── booking_service.py         # Flight generation, pricing logic
│   ├── prediction_service.py      # ML prediction wrapper
│   ├── pricing_service.py         # Loyalty tier & discount calculations
│   ├── chatbot_service.py         # OpenRouter LLM integration
│   ├── weather_service.py         # Real weather API calls
│   └── boarding_pass.py           # PDF generation (ReportLab)
│
├── data/
│   └── airline_customer_ml.csv    # 1000+ customer profiles
│
└── utils/                          # (Placeholder for helpers)
```

### Tech Stack

- **Frontend:** Streamlit (Python web framework)
- **Backend:** Python 3.8+
- **Database:** MySQL 5.7+
- **ML:** scikit-learn (RandomForest for travel frequency prediction)
- **PDF:** ReportLab (boarding pass generation)
- **AI:** OpenRouter API (chatbot)
- **Security:** bcrypt (password hashing)
- **Data:** pandas, numpy
- **Styling:** Custom CSS + Playfair Display fonts

---

## 💾 Database Schema

### Users Table
```sql
CREATE TABLE users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(100) UNIQUE NOT NULL,
  password VARCHAR(255) NOT NULL (bcrypt),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Customers Table
```sql
CREATE TABLE customers (
  id INT PRIMARY KEY,
  username VARCHAR(100),
  age INT,
  avg_flight_distance FLOAT,
  avg_departure_delay FLOAT,
  avg_arrival_delay FLOAT,
  avg_service_score FLOAT,
  avg_spending FLOAT,
  loyalty_score FLOAT,
  recency_days INT
);
```

### Bookings Table
```sql
CREATE TABLE bookings (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT,
  flight_number VARCHAR(20),
  airline VARCHAR(50),
  origin VARCHAR(50),
  destination VARCHAR(50),
  departure_time DATETIME,
  arrival_time DATETIME,
  seat VARCHAR(10),
  travel_class VARCHAR(20),
  price_paid FLOAT,
  plan_used VARCHAR(50),
  status VARCHAR(20),
  booking_date TIMESTAMP
);
```

### Predictions Table
```sql
CREATE TABLE predictions (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT,
  predicted_travel_frequency FLOAT,
  customer_segment VARCHAR(100),
  recommended_plan VARCHAR(100),
  created_at TIMESTAMP
);
```

---

## 🤖 Machine Learning

### Model: Travel Frequency Prediction

**Type:** Random Forest Regressor (scikit-learn)

**Input Features (8):**
1. Age
2. Average flight distance
3. Average departure delay
4. Average arrival delay
5. Average service score
6. Average spending
7. Loyalty score
8. Days since last flight (recency)

**Output:**
- Predicted annual trips (regression)
- Customer segment classification (Occasional/Regular/Frequent)
- Recommended plan (Basic/Standard/Premium)

**Training:**
```bash
python model/train_model.py
```
Loads `data/airline_customer_ml.csv`, trains on 80% split, evaluates MAE, saves to `model/model.pkl`

**Retraining:**
Admin panel includes button to retrain on latest booking data.

---

## 🔐 Security

- **Password Hashing:** bcrypt with salt
- **Database Credentials:** Environment variables (.env not committed)
- **API Keys:** OpenRouter key stored securely
- **Session State:** Streamlit session isolation per user

---

## 📊 Usage Examples

### Example 1: First-Time User Login
1. Visit http://localhost:8501
2. Click "🚀 Log In" on demo account (e.g., CUST00002 | flyer123)
3. System loads profile → Runs ML prediction → Shows Home dashboard
4. View personalized segment, tier, and benefits

### Example 2: Book a Flight
1. Click "✈️ Book Flight" in sidebar
2. Select origin (New York), destination (London), date, class
3. Click "🔍 Search Flights"
4. System generates 6-12 realistic options with AI pricing
5. Select flight → Confirm booking → Download boarding pass (PDF)
6. Flight now visible in "🌍 My Trips"

### Example 3: Progress Through Loyalty Tiers
1. Complete multiple bookings (each ~$50-300)
2. Visit "🎁 Deals" page
3. Watch progress bar move as you unlock:
   - Silver (5 flights / $250 spent)
   - Gold (10 flights / $500 spent)
   - Platinum (20 flights / $1000 spent)
   - ...up to Immortal
4. Unlock tier benefits (discounts, lounges, upgrades)

### Example 4: Chat with Luna
1. Click "💬 Luna Chat"
2. Ask: "Best weather for beach vacation under $1000?"
3. Luna responds with destination suggestions, flight tips, packing advice

---

## 🛠️ Configuration

### Environment Variables (.env)
```env
# Database
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=airline_db

# API
OPENROUTER_API_KEY=your_key_here

# Optional
DEBUG=false
```

### Streamlit Config
Default settings in `app.py`:
- Layout: Wide (1200px max-width)
- Theme: Custom CSS (dark navy + gold)
- Font: Playfair Display (serif) + Inter (sans-serif)

---

## 📥 Installation & Development

### From Source
```bash
git clone https://github.com/aashitarai/Skylux-Airlines.git
cd Skylux-Airlines/psdl_mini/airline_project
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your credentials
python db/seed_real_users.py
python model/train_model.py
streamlit run app.py
```

### Dependencies
See `requirements.txt`:
```
streamlit
pandas
numpy
scikit-learn
mysql-connector-python
bcrypt
python-dotenv
matplotlib
seaborn
reportlab
requests
```

---

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Test thoroughly (especially with demo accounts)
5. Commit with clear messages
6. Push and submit a Pull Request

**Areas for contribution:**
- Additional loyalty tier benefits
- More chatbot integration (destination guides, reviews)
- Mobile-responsive design improvements
- Additional payment methods
- Seat selection UI
- Flight upgrade options
- Database optimizations

---

## 📝 License

This project is open source. See [LICENSE](LICENSE) file for details.

---

## 🙋 Support & Issues

- **Questions?** Open a GitHub Issue with details
- **Bug Report?** Include browser, Python version, error logs
- **Feature Request?** Describe use case and expected behavior
- **Demo Account Issues?** Check `.env` file and MySQL connection

---

## 👨‍💻 Author

**Aashit Arai**  
GitHub: [@aashitarai](https://github.com/aashitarai)

---

## 🎨 UI/UX Highlights

- **Luxury Theme** — Dark navy (#0a0f1a) + gold (#d4af37) color scheme
- **Typography** — Playfair Display for headings, Inter for body text
- **Animations** — Smooth hover effects, translate transforms, box shadows
- **Responsiveness** — Streamlit columns adapt to screen size
- **Accessibility** — High contrast text, clear button labels, form validation

---

## 📈 Roadmap

- [ ] User profile management & preference settings
- [ ] Integration with real airline APIs (Amadeus, Sabre)
- [ ] Multi-currency support
- [ ] Family/group booking
- [ ] Seat map visualization
- [ ] Mobile app (React Native)
- [ ] Advanced analytics dashboard
- [ ] Hotel + car rental bundling

---

**Enjoy your flight with SkyLux Airlines! ✈️🌍**