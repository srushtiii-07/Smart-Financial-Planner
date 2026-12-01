"""Application configuration loaded from environment variables."""

import os
from datetime import timedelta
from dotenv import load_dotenv

# Load .env file if present in project root (override=True ensures .env values take precedence over stale shell vars)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"), override=True)


class Config:
    """Base configuration class using environment variables."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-insecure-key-change-in-env")
    DEBUG = os.environ.get("FLASK_DEBUG", "False").lower() in ("true", "1", "yes")

    # Session security settings
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    # MySQL configuration (never hardcode real passwords)
    DB_HOST = os.environ.get("DB_HOST", "localhost").strip()
    DB_PORT = int(os.environ.get("DB_PORT", "3306"))
    DB_USER = os.environ.get("DB_USER", "root").strip()
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
    DB_NAME = os.environ.get("DB_NAME", "finance_db").strip()


class TestConfig(Config):
    """Configuration used during automated testing."""

    TESTING = True
    SECRET_KEY = "test-secret-key-for-unit-tests"
    WTF_CSRF_ENABLED = False
