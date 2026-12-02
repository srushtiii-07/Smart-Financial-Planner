"""Initialize the MySQL database schema and seed educational & demo sample data.

Usage:
    python database/init_db.py
    python database/init_db.py --no-demo
"""

import argparse
import os
import re
import sys
from datetime import date, timedelta

import pymysql
from werkzeug.security import generate_password_hash

# Allow importing project root config
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from config import Config  # noqa: E402


def execute_sql_file(cursor, filepath, target_db=None):
    """Read and execute semicolon-delimited SQL statements from a file."""
    with open(filepath, "r", encoding="utf-8") as f:
        sql_content = f.read()

    # Strip full-line comments and execute each non-empty statement
    lines = []
    for line in sql_content.splitlines():
        stripped = line.strip()
        if stripped.startswith("--") or not stripped:
            continue
        lines.append(line)
    cleaned_sql = "\n".join(lines)

    for statement in cleaned_sql.split(";"):
        stmt = statement.strip()
        if not stmt:
            continue
        upper_stmt = stmt.upper()
        if target_db and (
            upper_stmt.startswith("CREATE DATABASE")
            or upper_stmt.startswith("USE ")
        ):
            continue
        cursor.execute(stmt)


def seed_demo_user(cursor):
    """Create a demo user with realistic current-month data for presentation."""
    demo_email = "demo@smartfinance.local"
    cursor.execute("SELECT id FROM users WHERE email = %s", (demo_email,))
    existing = cursor.fetchone()
    if existing:
        print(f"Demo user '{demo_email}' already exists (id={existing['id']}). Skipping demo data.")
        return

    password_hash = generate_password_hash("Demo@1234")
    cursor.execute(
        """
        INSERT INTO users (full_name, email, password_hash, user_type, currency)
        VALUES (%s, %s, %s, %s, %s)
        """,
        ("Aarav Sharma", demo_email, password_hash, "salaried", "INR"),
    )
    user_id = cursor.lastrowid

    # Map category names -> ids
    cursor.execute("SELECT id, name, type FROM categories WHERE user_id IS NULL")
    cat_map = {(row["name"], row["type"]): row["id"] for row in cursor.fetchall()}

    today = date.today()
    cur_month_start = today.replace(day=1)

    def shift_month(base_date, months_back):
        year = base_date.year
        month = base_date.month - months_back
        while month <= 0:
            month += 12
            year -= 1
        return base_date.replace(year=year, month=month, day=min(base_date.day, 28))

    # Multi-month transactions so charts & reports have rich history
    sample_txns = []
    for m_back in range(5, 0, -1):
        m_date = shift_month(cur_month_start, m_back)
        sample_txns.extend([
            (cat_map[("Salary", "income")], "income", 52000.00, "Monthly Salary", m_date.replace(day=1), "Bank Transfer"),
            (cat_map[("Freelance & Side Income", "income")], "income", 5500.00 + m_back * 400, "Weekend Design Project", m_date.replace(day=14), "UPI / Bank"),
            (cat_map[("Housing & Rent", "expense")], "expense", 14500.00, "Apartment Rent", m_date.replace(day=3), "Bank Transfer"),
            (cat_map[("Food & Groceries", "expense")], "expense", 6800.00 + m_back * 250, "Supermarket & Fresh Produce", m_date.replace(day=8), "UPI / Bank"),
            (cat_map[("Utilities & Bills", "expense")], "expense", 3100.00, "Electricity, Internet & Mobile", m_date.replace(day=10), "Auto-Debit"),
            (cat_map[("Transport & Fuel", "expense")], "expense", 2600.00, "Metro Pass & Fuel", m_date.replace(day=15), "Card"),
            (cat_map[("Entertainment & Dining", "expense")], "expense", 2900.00, "Family Dinner & Movies", m_date.replace(day=21), "Card"),
        ])

    # Current month transactions (designed to demonstrate <80%, 80%+ warning, and >100% exceeded alerts)
    cur_day = lambda d: cur_month_start.replace(day=min(d, today.day))
    sample_txns.extend([
        (cat_map[("Salary", "income")], "income", 55000.00, "Monthly Net Salary", cur_month_start, "Bank Transfer"),
        (cat_map[("Freelance & Side Income", "income")], "income", 7500.00, "Web Consulting Fee", cur_day(5), "UPI / Bank"),
        (cat_map[("Housing & Rent", "expense")], "expense", 14500.00, "Monthly House Rent", cur_day(2), "Bank Transfer"),
        (cat_map[("Food & Groceries", "expense")], "expense", 5400.00, "Monthly Groceries & Vegetables", cur_day(4), "UPI / Bank"),
        (cat_map[("Food & Groceries", "expense")], "expense", 1800.00, "Weekly Pantry Refill", cur_day(11), "UPI / Bank"),
        (cat_map[("Utilities & Bills", "expense")], "expense", 3350.00, "Electricity + Broadband + Gas", cur_day(6), "Auto-Debit"),
        (cat_map[("Transport & Fuel", "expense")], "expense", 2200.00, "Fuel & Metro Card Top-up", cur_day(8), "Card"),
        (cat_map[("Education & Books", "expense")], "expense", 1900.00, "Certification Course & Books", cur_day(9), "Card"),
        (cat_map[("Entertainment & Dining", "expense")], "expense", 3600.00, "Weekend Outing & Subscriptions", cur_day(12), "Card"),
        (cat_map[("Healthcare", "expense")], "expense", 1250.00, "Pharmacy & Dental Checkup", cur_day(13), "UPI / Bank"),
    ])

    for cat_id, t_type, amount, desc, t_date, method in sample_txns:
        cursor.execute(
            """
            INSERT INTO transactions (user_id, category_id, type, amount, description, transaction_date, payment_method)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (user_id, cat_id, t_type, amount, desc, t_date, method),
        )

    # Current month budgets:
    # Food & Groceries: spent 7200 / 8000 => 90% (80%+ Warning Alert!)
    # Entertainment & Dining: spent 3600 / 3000 => 120% (100%+ Exceeded Alert!)
    # Utilities & Bills: spent 3350 / 4000 => 83.75% (80%+ Warning Alert!)
    # Housing & Rent: spent 14500 / 15000 => 96.67% (or 16000 => 90%) -> let's set 16500 (87.9%) or 18000 (80.6%)
    # Transport & Fuel: spent 2200 / 4000 => 55% (Healthy)
    cur_month_str = today.strftime("%Y-%m")
    sample_budgets = [
        (cat_map[("Housing & Rent", "expense")], 18000.00),
        (cat_map[("Food & Groceries", "expense")], 8000.00),
        (cat_map[("Utilities & Bills", "expense")], 4000.00),
        (cat_map[("Transport & Fuel", "expense")], 4000.00),
        (cat_map[("Entertainment & Dining", "expense")], 3000.00),
        (cat_map[("Education & Books", "expense")], 3500.00),
    ]
    for cat_id, limit_val in sample_budgets:
        cursor.execute(
            """
            INSERT INTO budgets (user_id, category_id, budget_month, monthly_limit)
            VALUES (%s, %s, %s, %s)
            """,
            (user_id, cat_id, cur_month_str, limit_val),
        )

    # Sample savings goals with future deadlines
    sample_goals = [
        ("Emergency Reserve (3 Months)", 120000.00, 68000.00, today + timedelta(days=180), "Keep in liquid savings account for unexpected medical or family needs."),
        ("Laptop Upgrade for College/Work", 65000.00, 42000.00, today + timedelta(days=90), "Target mid-range productivity laptop without taking EMI debt."),
        ("Family Annual Vacation", 40000.00, 15000.00, today + timedelta(days=240), "Save monthly to pay flights and stay completely upfront."),
    ]
    for title, target, current, deadline, notes in sample_goals:
        status = "completed" if current >= target else "active"
        cursor.execute(
            """
            INSERT INTO savings_goals (user_id, title, target_amount, current_amount, deadline, notes, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (user_id, title, target, current, deadline, notes, status),
        )

    print(f"Seeded demo user '{demo_email}' (Password: Demo@1234) with sample transactions, budgets, and goals.")


def main():
    parser = argparse.ArgumentParser(description="Initialize MySQL database for Smart Financial Planner.")
    parser.add_argument("--no-demo", action="store_true", help="Skip creating the demo presentation user.")
    args = parser.parse_args()

    db_dir = os.path.dirname(os.path.abspath(__file__))
    schema_path = os.path.join(db_dir, "schema.sql")
    seed_path = os.path.join(db_dir, "seed_data.sql")

    db_name = Config.DB_NAME
    if not re.match(r"^[A-Za-z0-9_$]+$", db_name):
        print(f"Invalid DB_NAME '{db_name}'. Use only letters, numbers, underscores, and '$'.", file=sys.stderr)
        sys.exit(1)

    print(f"Connecting to MySQL at {Config.DB_HOST}:{Config.DB_PORT} as '{Config.DB_USER}' (target DB: '{db_name}')...")
    connect_kwargs = {
        "host": Config.DB_HOST,
        "port": Config.DB_PORT,
        "user": Config.DB_USER,
        "password": Config.DB_PASSWORD,
        "charset": "utf8mb4",
        "cursorclass": pymysql.cursors.DictCursor,
        "autocommit": False,
        "connect_timeout": 10,
    }
    if getattr(Config, "DB_SSL", False):
        ssl_ca = getattr(Config, "DB_SSL_CA", "")
        connect_kwargs["ssl"] = {"ca": ssl_ca} if ssl_ca else {"ssl": {}}
        if not getattr(Config, "DB_SSL_VERIFY", True):
            connect_kwargs["ssl_verify_cert"] = False
            connect_kwargs["ssl_verify_identity"] = False

    try:
        conn = pymysql.connect(**connect_kwargs)
    except pymysql.err.OperationalError as exc:
        code = exc.args[0] if exc.args else None
        if code == 1045:
            print(
                f"MySQL authentication failed (1045) for user '{Config.DB_USER}' at '{Config.DB_HOST}:{Config.DB_PORT}'. "
                "Update DB_USER and DB_PASSWORD in .env and retry.",
                file=sys.stderr,
            )
        else:
            print(f"Could not connect to MySQL ({code}): {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        with conn.cursor() as cursor:
            try:
                cursor.execute(
                    f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            except pymysql.err.OperationalError as db_exc:
                # Managed cloud MySQL hosts (e.g. PythonAnywhere, Aiven) often pre-create the database
                # and restrict CREATE DATABASE privileges (error 1044). Fall through and USE it directly.
                if not db_exc.args or db_exc.args[0] != 1044:
                    raise
            cursor.execute(f"USE `{db_name}`")
            print("Executing schema.sql (creating any missing tables)...")
            execute_sql_file(cursor, schema_path, target_db=db_name)
            print("Executing seed_data.sql (seeding any missing default data)...")
            execute_sql_file(cursor, seed_path, target_db=db_name)
            if not args.no_demo:
                seed_demo_user(cursor)
        conn.commit()
        print("Database initialization completed successfully!")
    except Exception as exc:
        conn.rollback()
        print(f"Database initialization failed: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
