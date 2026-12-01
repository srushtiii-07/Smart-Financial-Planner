"""Monthly Budgets & 80%/100% Alert REST API routes."""

from datetime import date
from flask import Blueprint, jsonify, request
from backend.models import BudgetModel, CategoryModel
from backend.utils.auth_helpers import current_user_id, login_required_api
from backend.utils.calculations import enrich_budget_row
from backend.utils.validators import is_valid_month, parse_positive_amount

budgets_bp = Blueprint("budgets", __name__, url_prefix="/api/budgets")


@budgets_bp.route("", methods=["GET"])
@login_required_api
def list_budgets():
    user_id = current_user_id()
    month_str = (request.args.get("month") or date.today().strftime("%Y-%m")).strip()
    if not is_valid_month(month_str):
        return jsonify({"error": "Invalid month format. Expected YYYY-MM."}), 400

    rows = BudgetModel.list_with_spending(user_id, month_str)
    items = [enrich_budget_row(r) for r in rows]

    alerts = [b for b in items if b["alert_level"] in ("warning", "exceeded")]
    total_budget = round(sum(b["monthly_limit"] for b in items), 2)
    total_spent = round(sum(b["spent_amount"] for b in items), 2)
    remaining_budget = round(total_budget - total_spent, 2)

    return jsonify({
        "month": month_str,
        "budgets": items,
        "alerts": alerts,
        "summary": {
            "total_budget": total_budget,
            "total_spent": total_spent,
            "remaining_budget": remaining_budget,
            "alert_count": len(alerts),
        },
    }), 200


@budgets_bp.route("", methods=["POST"])
@login_required_api
def save_budget():
    user_id = current_user_id()
    data = request.get_json(silent=True) or {}

    try:
        category_id = int(data.get("category_id"))
    except (TypeError, ValueError):
        return jsonify({"error": "Please select a valid expense category."}), 400

    category = CategoryModel.find_accessible(category_id, user_id)
    if not category or category["type"] != "expense":
        return jsonify({"error": "Budgets can only be set for expense categories."}), 400

    month_str = (data.get("budget_month") or date.today().strftime("%Y-%m")).strip()
    if not is_valid_month(month_str):
        return jsonify({"error": "Invalid budget month. Expected YYYY-MM."}), 400

    monthly_limit, err = parse_positive_amount(data.get("monthly_limit"))
    if err:
        return jsonify({"error": err}), 400

    saved = BudgetModel.upsert(user_id, category_id, month_str, monthly_limit)
    # Re-fetch with spending for accurate alert state
    enriched_list = [
        enrich_budget_row(r)
        for r in BudgetModel.list_with_spending(user_id, month_str)
        if r["id"] == saved["id"]
    ]
    budget_item = enriched_list[0] if enriched_list else enrich_budget_row({**saved, "spent_amount": 0})

    return jsonify({
        "message": "Monthly budget saved successfully.",
        "budget": budget_item,
    }), 201


@budgets_bp.route("/<int:budget_id>", methods=["PUT"])
@login_required_api
def update_budget(budget_id):
    user_id = current_user_id()
    existing = BudgetModel.find_by_id(budget_id, user_id)
    if not existing:
        return jsonify({"error": "Budget not found."}), 404

    data = request.get_json(silent=True) or {}
    monthly_limit, err = parse_positive_amount(data.get("monthly_limit"))
    if err:
        return jsonify({"error": err}), 400

    BudgetModel.update_limit(budget_id, user_id, monthly_limit)
    enriched_list = [
        enrich_budget_row(r)
        for r in BudgetModel.list_with_spending(user_id, existing["budget_month"])
        if r["id"] == budget_id
    ]
    return jsonify({
        "message": "Budget limit updated.",
        "budget": enriched_list[0] if enriched_list else existing,
    }), 200


@budgets_bp.route("/<int:budget_id>", methods=["DELETE"])
@login_required_api
def delete_budget(budget_id):
    user_id = current_user_id()
    if not BudgetModel.delete(budget_id, user_id):
        return jsonify({"error": "Budget not found."}), 404
    return jsonify({"message": "Budget deleted successfully."}), 200
