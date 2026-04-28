import os
from contextlib import contextmanager
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import bcrypt
import mysql.connector
from dotenv import load_dotenv
from mysql.connector import Error

load_dotenv()


def connect_db(use_database: bool = True):
    config = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
    }
    if use_database:
        config["database"] = os.getenv("DB_NAME", "airline_db")
    return mysql.connector.connect(**config)


@contextmanager
def db_cursor(use_database: bool = True):
    connection = connect_db(use_database=use_database)
    cursor = connection.cursor(dictionary=True)
    try:
        yield connection, cursor
        connection.commit()
    finally:
        cursor.close()
        connection.close()


def create_tables() -> None:
    db_name = os.getenv("DB_NAME", "airline_db")

    with db_cursor(use_database=False) as (_, cursor):
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")

    with db_cursor() as (_, cursor):
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(100) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS customer_features (
                customer_id VARCHAR(50) PRIMARY KEY,
                age INT NOT NULL,
                avg_flight_distance FLOAT NOT NULL,
                avg_departure_delay FLOAT NOT NULL,
                avg_arrival_delay FLOAT NOT NULL,
                avg_service_score FLOAT NOT NULL,
                avg_spending FLOAT NOT NULL,
                loyalty_score FLOAT NOT NULL,
                recency_days INT NOT NULL,
                travel_frequency FLOAT NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                predicted_travel_frequency FLOAT NOT NULL,
                customer_segment VARCHAR(100) NOT NULL,
                recommended_plan VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS bookings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                flight_number VARCHAR(20) NOT NULL DEFAULT '',
                airline VARCHAR(100) NOT NULL DEFAULT '',
                aircraft VARCHAR(100) NOT NULL DEFAULT '',
                origin VARCHAR(100) NOT NULL DEFAULT '',
                destination VARCHAR(100) NOT NULL DEFAULT '',
                origin_terminal VARCHAR(20) NOT NULL DEFAULT '',
                destination_terminal VARCHAR(20) NOT NULL DEFAULT '',
                origin_gate VARCHAR(20) NOT NULL DEFAULT '',
                destination_gate VARCHAR(20) NOT NULL DEFAULT '',
                seat VARCHAR(10) NOT NULL DEFAULT '',
                travel_class VARCHAR(50) NOT NULL DEFAULT 'Economy',
                passengers INT NOT NULL DEFAULT 1,
                flight_distance FLOAT NOT NULL,
                price_paid FLOAT NOT NULL,
                plan_used VARCHAR(100) NOT NULL,
                departure_time DATETIME NULL,
                arrival_time DATETIME NULL,
                booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status ENUM('CONFIRMED', 'CANCELLED') NOT NULL DEFAULT 'CONFIRMED',
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """
        )


def get_user_booking_stats(user_id: int) -> Dict:
    with db_cursor() as (_, cursor):
        cursor.execute(
            """
            SELECT COUNT(*) as booking_count, COALESCE(SUM(price_paid), 0) as total_spent,
                   COALESCE(AVG(price_paid), 0) as avg_price, MIN(booking_date) as first_booking
            FROM bookings
            WHERE user_id = %s
            """,
            (user_id,),
        )
        return cursor.fetchone()


def fetch_user_bookings(user_id: int) -> List[Dict]:
    with db_cursor() as (_, cursor):
        cursor.execute(
            """
            SELECT id, user_id, flight_number, airline, aircraft, origin, destination,
                   origin_terminal, destination_terminal, origin_gate, destination_gate,
                   seat, travel_class, passengers, flight_distance, price_paid, plan_used,
                   departure_time, arrival_time, booking_date, status
            FROM bookings
            WHERE user_id = %s
            ORDER BY booking_date DESC
            """,
            (user_id,),
        )
        return cursor.fetchall()


def create_booking(
    user_id: int,
    flight_distance: float,
    price_paid: float,
    plan_used: str,
    flight_number: str = "",
    airline: str = "",
    aircraft: str = "",
    origin: str = "",
    destination: str = "",
    origin_terminal: str = "",
    destination_terminal: str = "",
    origin_gate: str = "",
    destination_gate: str = "",
    seat: str = "",
    travel_class: str = "Economy",
    passengers: int = 1,
    departure_time: Optional[datetime] = None,
    arrival_time: Optional[datetime] = None,
    status: str = "CONFIRMED",
) -> None:
    with db_cursor() as (_, cursor):
        cursor.execute(
            """
            INSERT INTO bookings (
                user_id, flight_number, airline, aircraft, origin, destination,
                origin_terminal, destination_terminal, origin_gate, destination_gate,
                seat, travel_class, passengers, flight_distance, price_paid, plan_used,
                departure_time, arrival_time, status
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id, flight_number, airline, aircraft, origin, destination,
                origin_terminal, destination_terminal, origin_gate, destination_gate,
                seat, travel_class, passengers, flight_distance, price_paid, plan_used,
                departure_time, arrival_time, status,
            ),
        )


def insert_user(username: str, password: str) -> bool:
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    try:
        with db_cursor() as (_, cursor):
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (%s, %s)",
                (username, password_hash),
            )
        return True
    except Error:
        return False


def insert_user_with_id(username: str, password: str) -> Optional[int]:
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    try:
        with db_cursor() as (_, cursor):
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (%s, %s)",
                (username, password_hash),
            )
            return cursor.lastrowid
    except Error:
        return None


def get_user(username: str) -> Optional[Dict]:
    with db_cursor() as (_, cursor):
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        return cursor.fetchone()


def verify_user_password(username: str, password: str) -> Optional[Dict]:
    user = get_user(username)
    if not user:
        return None
    is_valid = bcrypt.checkpw(password.encode("utf-8"), user["password"].encode("utf-8"))
    return user if is_valid else None


def insert_customer_data_from_csv(records: List[Tuple]) -> int:
    if not records:
        return 0
    with db_cursor() as (_, cursor):
        cursor.executemany(
            """
            INSERT INTO customer_features (
                customer_id, age, avg_flight_distance, avg_departure_delay,
                avg_arrival_delay, avg_service_score, avg_spending, loyalty_score,
                recency_days, travel_frequency
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                age = VALUES(age),
                avg_flight_distance = VALUES(avg_flight_distance),
                avg_departure_delay = VALUES(avg_departure_delay),
                avg_arrival_delay = VALUES(avg_arrival_delay),
                avg_service_score = VALUES(avg_service_score),
                avg_spending = VALUES(avg_spending),
                loyalty_score = VALUES(loyalty_score),
                recency_days = VALUES(recency_days),
                travel_frequency = VALUES(travel_frequency)
            """,
            records,
        )
        return cursor.rowcount


def get_customer_profile(customer_id: str) -> Optional[Dict]:
    with db_cursor() as (_, cursor):
        cursor.execute(
            """
            SELECT customer_id, age, avg_flight_distance, avg_departure_delay,
                   avg_arrival_delay, avg_service_score, avg_spending, loyalty_score,
                   recency_days, travel_frequency
            FROM customer_features
            WHERE customer_id = %s
            """,
            (customer_id,),
        )
        return cursor.fetchone()


def get_customer_features(limit: int = 5000) -> List[Dict]:
    with db_cursor() as (_, cursor):
        cursor.execute(
            """
            SELECT customer_id, age, avg_flight_distance, avg_departure_delay,
                   avg_arrival_delay, avg_service_score, avg_spending, loyalty_score,
                   recency_days, travel_frequency
            FROM customer_features
            LIMIT %s
            """,
            (limit,),
        )
        return cursor.fetchall()


def save_prediction(
    user_id: int,
    predicted_travel_frequency: float,
    customer_segment: str,
    recommended_plan: str,
) -> None:
    with db_cursor() as (_, cursor):
        cursor.execute(
            """
            INSERT INTO predictions (user_id, predicted_travel_frequency, customer_segment, recommended_plan)
            VALUES (%s, %s, %s, %s)
            """,
            (user_id, predicted_travel_frequency, customer_segment, recommended_plan),
        )


def fetch_user_predictions(user_id: int) -> List[Dict]:
    with db_cursor() as (_, cursor):
        cursor.execute(
            """
            SELECT id, user_id, predicted_travel_frequency, customer_segment, recommended_plan, created_at
            FROM predictions
            WHERE user_id = %s
            ORDER BY created_at DESC
            """,
            (user_id,),
        )
        return cursor.fetchall()


def fetch_all_users() -> List[Dict]:
    with db_cursor() as (_, cursor):
        cursor.execute("SELECT id, username, created_at FROM users ORDER BY created_at DESC")
        return cursor.fetchall()


def fetch_all_bookings() -> List[Dict]:
    with db_cursor() as (_, cursor):
        cursor.execute(
            """
            SELECT b.id, b.user_id, u.username, b.flight_number, b.airline, b.origin, b.destination,
                   b.seat, b.travel_class, b.passengers, b.flight_distance, b.price_paid,
                   b.plan_used, b.departure_time, b.booking_date, b.status
            FROM bookings b
            JOIN users u ON u.id = b.user_id
            ORDER BY b.booking_date DESC
            """
        )
        return cursor.fetchall()


def fetch_all_predictions() -> List[Dict]:
    with db_cursor() as (_, cursor):
        cursor.execute(
            """
            SELECT p.id, p.user_id, u.username, p.predicted_travel_frequency, p.customer_segment, p.recommended_plan, p.created_at
            FROM predictions p
            JOIN users u ON u.id = p.user_id
            ORDER BY p.created_at DESC
            """
        )
        return cursor.fetchall()
