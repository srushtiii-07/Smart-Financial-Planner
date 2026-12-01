"""Dashboard aggregation REST API route."""

from datetime import date
from flask import Blueprint, jsonify, request
from backend.models import BudgetModel, SavingsGoalModel, TransactionModel, month_bounds
from backend.utils.auth_helpers import current_user_id, login_required_api
from backend.utils.calculations import enrich_budget_row, enrich_savings_goal
from backend.utils.validators import is_valid_month

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api")


@dashboard_bp.route("/dashboard", methods=["GET"])
@login_required_api
def get_dashboard_data():
    user_id = current_user_id()
    month_str = (request.args.get("month") or date.today().strftime("%Y-%m")).strip()
    if not is_valid_month(month_str):
        return jsonify({"error": "Invalid month format. Expected YYYY-MM."}), 400

    start_date, end_date = month_bounds(month_str)

    # Monthly income & expenses
    totals = TransactionModel.get_totals(user_id, start_date=start_date, end_date=end_date)
    total_income = totals["total_income"]
    total_expenses = totals["total_expenses"]
    net_monthly_savings = round(total_income - total_expenses, 2)

    # Budgets & remaining budget
    budget_rows = BudgetModel.list_with_spending(user_id, month_str)
    enriched_budgets = [enrich_budget_row(b) for b in budget_rows]
    budget_alerts = [b for b in enriched_budgets if b["alert_level"] in ("warning", "exceeded")]

    total_budget_limit = round(sum(b["monthly_limit"] for b in enriched_budgets), 2)
    total_budget_spent = round(sum(b["spent_amount"] for b in enriched_budgets), 2)
    budget_configured = len(enriched_budgets) > 0
    remaining_budget = (
        round(total_budget_limit - total_budget_spent, 2)
        if budget_configured
        else net_monthly_savings
    )

    # Savings goals progress & cumulative saved amount
    goal_rows = SavingsGoalModel.list_for_user(user_id)
    enriched_goals = [enrich_savings_goal(g) for g in goal_rows]
    total_goal_savings = round(sum(g["current_amount"] for g in enriched_goals), 2)

    # Category expense breakdown for Doughnut chart
    raw_categories = TransactionModel.get_expense_by_category(
        user_id, start_date=start_date, end_date=end_date
    )
    expense_by_category = [
        {
            "category_id": r["category_id"],
            "category_name": r["category_name"],
            "color": r["color"],
            "total_amount": round(float(r["total_amount"]), 2),
            "transaction_count": int(r["transaction_count"]),
        }
        for r in raw_categories
    ]

    # 6-month Income vs Expense chart series
    monthly_trend = TransactionModel.get_monthly_income_vs_expense(user_id, months=6)

    # Recent transactions (latest 6 overall)
    recent_rows = TransactionModel.list_for_user(user_id, limit=6)
    recent_transactions = [
        {
            "id": r["id"],
            "category_name": r["category_name"],
            "category_color": r.get("category_color", "#2563EB"),
            "type": r["type"],
            "amount": round(float(r["amount"]), 2),
            "description": r["description"],
            "transaction_date": (
                r["transaction_date"].strftime("%Y-%m-%d")
                if hasattr(r["transaction_date"], "strftime")
                else str(r["transaction_date"])
            ),
            "payment_method": r["payment_method"],
        }
        for r in recent_rows
    ]

    return jsonify({
        "month": month_str,
        "kpis": {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "total_savings": total_goal_savings,
            "net_monthly_savings": net_monthly_savings,
            "remaining_budget": remaining_budget,
            "total_budget_limit": total_budget_limit,
            "budget_configured": budget_configured,
        },
        "expense_by_category": expense_by_category,
        "monthly_trend": monthly_trend,
        "recent_transactions": recent_transactions,
        "savings_goals": enriched_goals,
        "budget_alerts": budget_alerts,
    }), 200
