"""Financial calculation helpers for budget alerts and automatic savings goals."""

from datetime import date, datetime


def evaluate_budget_status(spent_amount, monthly_limit):
    """Compute budget usage percentage, remaining balance, and alert status.

    Alert rules:
      - >= 100% -> alert_level = 'exceeded'
      - >= 80% and < 100% -> alert_level = 'warning'
      - < 80% -> alert_level = 'ok'
    """
    spent = round(float(spent_amount or 0), 2)
    limit_val = round(float(monthly_limit or 0), 2)

    if limit_val <= 0:
        return {
            "spent_amount": spent,
            "monthly_limit": limit_val,
            "remaining_amount": 0.0,
            "percentage": 0.0,
            "alert_level": "ok",
            "alert_message": "",
        }

    percentage = round((spent / limit_val) * 100, 1)
    remaining = round(limit_val - spent, 2)

    if percentage > 100.0:
        alert_level = "exceeded"
        over_by = round(spent - limit_val, 2)
        alert_message = (
            f"Budget exceeded ({percentage:.1f}% used). "
            f"Overspent by {over_by:,.2f}."
        )
    elif percentage == 100.0:
        alert_level = "exceeded"
        alert_message = "100% of monthly budget reached! No remaining allowance."
    elif percentage >= 80.0:
        alert_level = "warning"
        alert_message = (
            f"Approaching limit: {percentage:.1f}% of monthly budget used."
        )
    else:
        alert_level = "ok"
        alert_message = ""

    return {
        "spent_amount": spent,
        "monthly_limit": limit_val,
        "remaining_amount": remaining,
        "percentage": percentage,
        "alert_level": alert_level,
        "alert_message": alert_message,
    }


def enrich_budget_row(row):
    """Attach calculated budget usage and alert fields to a DB budget row."""
    metrics = evaluate_budget_status(row.get("spent_amount"), row.get("monthly_limit"))
    return {
        "id": row["id"],
        "category_id": row["category_id"],
        "category_name": row["category_name"],
        "category_color": row.get("category_color", "#2563EB"),
        "budget_month": row["budget_month"],
        **metrics,
    }


def calculate_savings_metrics(target_amount, current_amount, deadline, today_date=None):
    """Calculate automatic daily, weekly, and monthly savings needed to hit a goal."""
    target = round(float(target_amount or 0), 2)
    current = round(float(current_amount or 0), 2)
    today_date = today_date or date.today()

    if isinstance(deadline, str):
        deadline_date = datetime.strptime(deadline, "%Y-%m-%d").date()
    elif isinstance(deadline, datetime):
        deadline_date = deadline.date()
    else:
        deadline_date = deadline

    remaining = round(max(target - current, 0.0), 2)
    progress_percent = round(min((current / target) * 100, 100.0), 1) if target > 0 else 0.0
    days_remaining = (deadline_date - today_date).days

    if remaining <= 0:
        return {
            "remaining_amount": 0.0,
            "progress_percent": 100.0,
            "days_remaining": max(days_remaining, 0),
            "required_daily": 0.0,
            "required_weekly": 0.0,
            "required_monthly": 0.0,
            "schedule_status": "completed",
            "recommendation": "Goal achieved! Consider setting a new financial milestone.",
        }

    if days_remaining <= 0:
        return {
            "remaining_amount": remaining,
            "progress_percent": progress_percent,
            "days_remaining": days_remaining,
            "required_daily": remaining,
            "required_weekly": remaining,
            "required_monthly": remaining,
            "schedule_status": "overdue",
            "recommendation": "Deadline has passed. Extend the deadline or contribute the remaining balance.",
        }

    required_daily = round(remaining / days_remaining, 2)
    weeks_left = max(days_remaining / 7.0, 1.0)
    months_left = max(days_remaining / 30.0, 1.0)
    required_weekly = round(remaining / weeks_left, 2)
    required_monthly = round(remaining / months_left, 2)

    return {
        "remaining_amount": remaining,
        "progress_percent": progress_percent,
        "days_remaining": days_remaining,
        "required_daily": required_daily,
        "required_weekly": required_weekly,
        "required_monthly": required_monthly,
        "schedule_status": "on_track",
        "recommendation": (
            f"Save {required_monthly:,.2f}/month ({required_weekly:,.2f}/week) "
            f"for the next {days_remaining} days to reach your goal."
        ),
    }


def enrich_savings_goal(row, today_date=None):
    """Attach automatic savings calculations to a DB savings goal row."""
    deadline = row["deadline"]
    deadline_str = deadline.strftime("%Y-%m-%d") if hasattr(deadline, "strftime") else str(deadline)
    metrics = calculate_savings_metrics(
        row["target_amount"],
        row["current_amount"],
        deadline,
        today_date=today_date,
    )
    return {
        "id": row["id"],
        "title": row["title"],
        "target_amount": round(float(row["target_amount"]), 2),
        "current_amount": round(float(row["current_amount"]), 2),
        "deadline": deadline_str,
        "notes": row.get("notes") or "",
        "status": row.get("status", "active"),
        **metrics,
    }
