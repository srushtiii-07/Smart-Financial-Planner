"""MySQL database connection and query helpers using PyMySQL."""

from contextlib import contextmanager
import pymysql
from flask import current_app


class DatabaseConnectionError(RuntimeError):
    """Safe database connection error without exposing secret credentials."""


def _default_connect(app):
    """Create a new PyMySQL connection using Flask app config."""
    host = app.config["DB_HOST"]
    port = app.config["DB_PORT"]
    user = app.config["DB_USER"]
    database = app.config["DB_NAME"]

    connect_kwargs = {
        "host": host,
        "port": port,
        "user": user,
        "password": app.config["DB_PASSWORD"],
        "database": database,
        "charset": "utf8mb4",
        "cursorclass": pymysql.cursors.DictCursor,
        "autocommit": False,
        "connect_timeout": 10,
    }
    if app.config.get("DB_SSL"):
        ssl_ca = app.config.get("DB_SSL_CA")
        connect_kwargs["ssl"] = {"ca": ssl_ca} if ssl_ca else {"ssl": {}}
        if not app.config.get("DB_SSL_VERIFY", True):
            connect_kwargs["ssl_verify_cert"] = False
            connect_kwargs["ssl_verify_identity"] = False

    try:
        return pymysql.connect(**connect_kwargs)
    except pymysql.err.OperationalError as exc:
        code = exc.args[0] if exc.args else None
        if code == 1045:
            raise DatabaseConnectionError(
                f"MySQL authentication failed (1045) for user '{user}' at '{host}:{port}'. "
                "Verify DB_USER and DB_PASSWORD in your .env file."
            ) from exc
        if code == 1049:
            raise DatabaseConnectionError(
                f"MySQL database '{database}' does not exist (1049). "
                "Run 'python database/init_db.py' to create the schema and seed data."
            ) from exc
        if code == 2003:
            raise DatabaseConnectionError(
                f"Cannot reach MySQL server at '{host}:{port}' (2003). "
                "Ensure the MySQL service is running."
            ) from exc
        raise DatabaseConnectionError(
            f"MySQL connection failed ({code}) for database '{database}' at '{host}:{port}'."
        ) from exc


@contextmanager
def get_db_connection():
    """Yield a MySQL connection with automatic commit/rollback and cleanup."""
    connect_fn = current_app.extensions.get("db_connect", _default_connect)
    conn = connect_fn(current_app)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def query_all(sql, params=()):
    """Execute a SELECT query and return all matching rows as dictionaries."""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            return list(cursor.fetchall())


def query_one(sql, params=()):
    """Execute a SELECT query and return a single row dictionary or None."""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchone()


def execute_query(sql, params=()):
    """Execute an INSERT, UPDATE, or DELETE statement and return (rowcount, lastrowid)."""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            rowcount = cursor.execute(sql, params)
            return rowcount, cursor.lastrowid
