"""Unit tests for input validation helpers."""

from datetime import date
from backend.utils.validators import (
    is_valid_month,
    parse_iso_date,
    parse_positive_amount,
    validate_email,
    validate_password,
)


def test_validate_email():
    assert validate_email("  Alice@Example.COM ") == "alice@example.com"
    assert validate_email("invalid-email") is None
    assert validate_email("") is None


def test_validate_password():
    ok, err = validate_password("secret123")
    assert ok is True and err is None

    ok, err = validate_password("123")
    assert ok is False and "at least 6" in err


def test_parse_positive_amount():
    amt, err = parse_positive_amount("1250.556")
    assert amt == 1250.56 and err is None

    amt, err = parse_positive_amount(0)
    assert amt is None and err is not None

    amt, err = parse_positive_amount(0, allow_zero=True)
    assert amt == 0.0 and err is None


def test_parse_iso_date_and_month():
    assert parse_iso_date("2026-11-25") == date(2026, 11, 25)
    assert parse_iso_date("25-11-2026") is None
    assert is_valid_month("2026-11") is True
    assert is_valid_month("2026-13") is False
