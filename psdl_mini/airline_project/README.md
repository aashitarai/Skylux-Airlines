# Airline Travel Prediction & Booking System

## 1) Install dependencies

```bash
pip install -r requirements.txt
```

## 2) Configure environment

Copy `.env.example` to `.env` and update values:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=airline_db
OPENROUTER_API_KEY=your_openrouter_api_key
```

## 3) MySQL setup

```sql
CREATE DATABASE airline_db;
```

## 4) Run the project setup commands

```bash
python db/init_db.py
python db/seed_data.py
python model/train_model.py
streamlit run app.py
```

## 5) Notes

- No hardcoded dashboard data is used; all records are loaded from MySQL.
- `db/seed_data.py` reads `data/airline_customer_ml.csv`, validates columns, removes missing/duplicate rows, and upserts customer records.
- Booking price formula: `distance * 5`, then surge, then plan discount from prediction segment and loyalty score.
