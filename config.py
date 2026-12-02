"""Application configuration loaded from environment variables."""

import os
from datetime import timedelta
from urllib.parse import unquote, urlparse
from dotenv import load_dotenv

# Load .env file if present in project root (override=True ensures .env values take precedence over stale shell vars)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"), override=True)


def _parse_database_url():
    """Parse optional DATABASE_URL / MYSQL_URL into connection fields."""
    raw_url = os.environ.get("DATABASE_URL") or os.environ.get("MYSQL_URL")
    if not raw_url:
        return {}
    parsed = urlparse(raw_url)
    return {
        "host": parsed.hostname or "",
        "port": parsed.port or 3306,
        "user": unquote(parsed.username or ""),
        "password": unquote(parsed.password or ""),
        "name": parsed.path.lstrip("/"),
    }


_URL_DB = _parse_database_url()


class Config:
    """Base configuration class using environment variables."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-insecure-key-change-in-env")
    DEBUG = os.environ.get("FLASK_DEBUG", "False").lower() in ("true", "1", "yes")

    # Session security settings
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "False").lower() in ("true", "1", "yes")
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    # MySQL configuration (never hardcode real passwords)
    DB_HOST = os.environ.get("DB_HOST", _URL_DB.get("host") or "localhost").strip()
    DB_PORT = int(os.environ.get("DB_PORT", _URL_DB.get("port") or 3306))
    DB_USER = os.environ.get("DB_USER", _URL_DB.get("user") or "root").strip()
    DB_PASSWORD = os.environ.get("DB_PASSWORD", _URL_DB.get("password") or "")
    DB_NAME = os.environ.get("DB_NAME", _URL_DB.get("name") or "finance_db").strip()
    DB_SSL = os.environ.get("DB_SSL", "False").lower() in ("true", "1", "yes")
    DB_SSL_CA = os.environ.get("DB_SSL_CA", "").strip()
    DB_SSL_VERIFY = os.environ.get("DB_SSL_VERIFY", "True").lower() in ("true", "1", "yes")


class TestConfig(Config):
    """Configuration used during automated testing."""

    TESTING = True
    SECRET_KEY = "test-secret-key-for-unit-tests"
    WTF_CSRF_ENABLED = False
