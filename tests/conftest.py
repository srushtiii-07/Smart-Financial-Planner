"""Pytest fixtures providing a Flask test client backed by an in-memory relational DB adapter."""

import os
import re
import sqlite3
import sys
import pytest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app  # noqa: E402
from config import TestConfig  # noqa: E402

TEST_SCHEMA_SQL = """
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    user_type TEXT NOT NULL DEFAULT 'citizen',
    currency TEXT NOT NULL DEFAULT 'INR',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NULL,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    color TEXT NOT NULL DEFAULT '#2563EB',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    type TEXT NOT NULL,
    amount REAL NOT NULL,
    description TEXT NOT NULL,
    transaction_date TEXT NOT NULL,
    payment_method TEXT NOT NULL DEFAULT 'UPI / Bank',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE budgets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    budget_month TEXT NOT NULL,
    monthly_limit REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, category_id, budget_month)
);

CREATE TABLE savings_goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    target_amount REAL NOT NULL,
    current_amount REAL NOT NULL DEFAULT 0.0,
    deadline TEXT NOT NULL,
    notes TEXT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE literacy_articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    audience TEXT NOT NULL DEFAULT 'Everyone',
    read_time TEXT NOT NULL DEFAULT '4 min read',
    summary TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE saving_tips (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    audience TEXT NOT NULL DEFAULT 'Everyone',
    impact_level TEXT NOT NULL DEFAULT 'Medium',
    tip_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO categories (user_id, name, type, color) VALUES
    (NULL, 'Salary', 'income', '#10B981'),
    (NULL, 'Freelance & Side Income', 'income', '#3B82F6'),
    (NULL, 'Food & Groceries', 'expense', '#EF4444'),
    (NULL, 'Housing & Rent', 'expense', '#F97316'),
    (NULL, 'Transport & Fuel', 'expense', '#3B82F6');

INSERT INTO literacy_articles (title, category, audience, read_time, summary, content) VALUES
    ('The 50/30/20 Rule', 'Budgeting Basics', 'Everyone', '4 min read', 'Simple budgeting framework.', 'Needs 50%, Wants 30%, Savings 20%.');

INSERT INTO saving_tips (title, audience, impact_level, tip_text) VALUES
    ('Pay Yourself First', 'Salaried', 'High', 'Save 20% on payday before spending.');
"""


class FakeCursor:
    """PyMySQL-compatible cursor wrapper over sqlite3 for fast isolated API tests."""

    def __init__(self, sqlite_cursor):
        self._cur = sqlite_cursor

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._cur.close()

    @staticmethod
    def _translate_sql(sql):
        # Convert MySQL %s placeholders and DATE_FORMAT to SQLite equivalents
        translated = re.sub(
            r"DATE_FORMAT\(\s*([a-zA-Z0-9_.]+)\s*,\s*'%%Y-%%m'\s*\)",
            r"strftime('%Y-%m', \1)",
            sql,
        )
        return translated.replace("%s", "?")

    def execute(self, sql, params=()):
        translated = self._translate_sql(sql)
        normalized = tuple(
            p.strftime("%Y-%m-%d") if hasattr(p, "strftime") else p
            for p in (params or ())
        )
        self._cur.execute(translated, normalized)
        return self._cur.rowcount

    def fetchall(self):
        return [dict(row) for row in self._cur.fetchall()]

    def fetchone(self):
        row = self._cur.fetchone()
        return dict(row) if row is not None else None

    @property
    def lastrowid(self):
        return self._cur.lastrowid


class FakeConnection:
    """Wrapper around a persistent in-memory sqlite3 connection that ignores close() per request."""

    def __init__(self, sqlite_conn):
        self._conn = sqlite_conn

    def cursor(self):
        return FakeCursor(self._conn.cursor())

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        # Keep the shared in-memory DB alive across requests within the same test
        pass


@pytest.fixture
def app():
    sqlite_conn = sqlite3.connect(":memory:", check_same_thread=False)
    sqlite_conn.row_factory = sqlite3.Row
    sqlite_conn.executescript(TEST_SCHEMA_SQL)
    sqlite_conn.commit()

    fake_conn = FakeConnection(sqlite_conn)
    flask_app = create_app(TestConfig, db_connect=lambda _app: fake_conn)
    yield flask_app
    sqlite_conn.close()


@pytest.fixture
def client(app):
    return app.test_client()
