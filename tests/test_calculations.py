"""Unit tests for budget alert evaluation and automatic savings goal calculations."""

from datetime import date, timedelta
from backend.utils.calculations import calculate_savings_metrics, evaluate_budget_status


def test_budget_status_under_80_percent():
    res = evaluate_budget_status(spent_amount=3000, monthly_limit=5000)
    assert res["percentage"] == 60.0
    assert res["remaining_amount"] == 2000.0
    assert res["alert_level"] == "ok"
    assert res["alert_message"] == ""


def test_budget_status_at_80_percent_triggers_warning():
    res = evaluate_budget_status(spent_amount=4000, monthly_limit=5000)
    assert res["percentage"] == 80.0
    assert res["alert_level"] == "warning"
    assert "80.0%" in res["alert_message"]


def test_budget_status_at_100_percent_triggers_exceeded():
    res = evaluate_budget_status(spent_amount=5000, monthly_limit=5000)
    assert res["percentage"] == 100.0
    assert res["remaining_amount"] == 0.0
    assert res["alert_level"] == "exceeded"


def test_budget_status_above_100_percent_triggers_exceeded():
    res = evaluate_budget_status(spent_amount=6250, monthly_limit=5000)
    assert res["percentage"] == 125.0
    assert res["remaining_amount"] == -1250.0
    assert res["alert_level"] == "exceeded"
    assert "Overspent by 1,250.00" in res["alert_message"]


def test_savings_metrics_future_deadline():
    today = date(2026, 11, 1)
    deadline = today + timedelta(days=90)
    res = calculate_savings_metrics(
        target_amount=12000,
        current_amount=3000,
        deadline=deadline,
        today_date=today,
    )
    assert res["remaining_amount"] == 9000.0
    assert res["progress_percent"] == 25.0
    assert res["days_remaining"] == 90
    assert res["required_daily"] == 100.0
    assert res["required_monthly"] == 3000.0
    assert res["schedule_status"] == "on_track"


def test_savings_metrics_completed_goal():
    today = date(2026, 11, 1)
    res = calculate_savings_metrics(
        target_amount=5000,
        current_amount=5500,
        deadline=today + timedelta(days=30),
        today_date=today,
    )
    assert res["remaining_amount"] == 0.0
    assert res["progress_percent"] == 100.0
    assert res["required_monthly"] == 0.0
    assert res["schedule_status"] == "completed"


def test_savings_metrics_overdue_goal():
    today = date(2026, 11, 10)
    res = calculate_savings_metrics(
        target_amount=5000,
        current_amount=2000,
        deadline=date(2026, 11, 1),
        today_date=today,
    )
    assert res["remaining_amount"] == 3000.0
    assert res["schedule_status"] == "overdue"
    assert res["required_monthly"] == 3000.0
