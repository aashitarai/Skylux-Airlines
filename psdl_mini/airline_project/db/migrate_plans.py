"""Migrate existing plan descriptions in DB to short plan names."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.db_connection import db_cursor


def migrate_bookings():
    with db_cursor() as (_, cursor):
        cursor.execute("SELECT id, plan_used FROM bookings")
        rows = cursor.fetchall()
        updated = 0
        for row in rows:
            old_plan = row["plan_used"]
            if " — " in old_plan:
                new_plan = old_plan.split(" — ")[0].strip()
                cursor.execute(
                    "UPDATE bookings SET plan_used = %s WHERE id = %s",
                    (new_plan, row["id"]),
                )
                updated += 1
        print(f"Updated {updated} booking(s).")


def migrate_predictions():
    with db_cursor() as (_, cursor):
        cursor.execute("SELECT id, recommended_plan FROM predictions")
        rows = cursor.fetchall()
        updated = 0
        for row in rows:
            old_plan = row["recommended_plan"]
            if " — " in old_plan:
                new_plan = old_plan.split(" — ")[0].strip()
                cursor.execute(
                    "UPDATE predictions SET recommended_plan = %s WHERE id = %s",
                    (new_plan, row["id"]),
                )
                updated += 1
        print(f"Updated {updated} prediction(s).")


if __name__ == "__main__":
    migrate_bookings()
    migrate_predictions()
    print("Migration complete.")

