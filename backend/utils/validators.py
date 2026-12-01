"""Input validation helpers for API requests."""

import re
from datetime import datetime

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MONTH_REGEX = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")

VALID_USER_TYPES = {"student", "family", "salaried", "citizen"}
VALID_CURRENCIES = {"INR", "USD", "EUR", "GBP"}
VALID_TX_TYPES = {"income", "expense"}


def validate_email(email):
    """Return normalized email if valid, else None."""
    if not isinstance(email, str):
        return None
    cleaned = email.strip().lower()
    if not cleaned or len(cleaned) > 190 or not EMAIL_REGEX.match(cleaned):
        return None
    return cleaned


def validate_password(password):
    """Ensure password is at least 6 characters long."""
    if not isinstance(password, str) or len(password) < 6:
        return False, "Password must be at least 6 characters long."
    if len(password) > 128:
        return False, "Password must not exceed 128 characters."
    return True, None


def parse_positive_amount(value, allow_zero=False):
    """Parse a numeric monetary amount and validate bounds."""
    try:
        amount = round(float(value), 2)
    except (TypeError, ValueError):
        return None, "Please enter a valid numeric amount."

    if allow_zero and amount < 0:
        return None, "Amount cannot be negative."
    if not allow_zero and amount <= 0:
        return None, "Amount must be greater than zero."
    if amount > 999_999_999.99:
        return None, "Amount exceeds the maximum supported value."
    return amount, None


def parse_iso_date(date_str):
    """Parse a YYYY-MM-DD date string into a datetime.date object."""
    if not isinstance(date_str, str):
        return None
    try:
        return datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def is_valid_month(month_str):
    """Check whether month_str matches YYYY-MM."""
    return isinstance(month_str, str) and bool(MONTH_REGEX.match(month_str.strip()))
