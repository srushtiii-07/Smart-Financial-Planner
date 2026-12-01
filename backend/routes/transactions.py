"""Transactions & Categories REST API routes."""

from flask import Blueprint, jsonify, request
from backend.models import BudgetModel, CategoryModel, TransactionModel
from backend.utils.auth_helpers import current_user_id, login_required_api
from backend.utils.calculations import enrich_budget_row
from backend.utils.validators import VALID_TX_TYPES, parse_iso_date, parse_positive_amount

transactions_bp = Blueprint("transactions", __name__, url_prefix="/api")


def _serialize_transaction(tx):
    t_date = tx["transaction_date"]
    return {
        "id": tx["id"],
        "category_id": tx["category_id"],
        "category_name": tx["category_name"],
        "category_color": tx.get("category_color", "#2563EB"),
        "type": tx["type"],
        "amount": round(float(tx["amount"]), 2),
        "description": tx["description"],
        "transaction_date": t_date.strftime("%Y-%m-%d") if hasattr(t_date, "strftime") else str(t_date),
        "payment_method": tx["payment_method"],
    }


def _check_category_budget_alert(user_id, category_id, tx_date):
    """Return enriched budget info if the category has an 80%+ or 100%+ alert for that month."""
    month_str = tx_date.strftime("%Y-%m") if hasattr(tx_date, "strftime") else str(tx_date)[:7]
    budgets = BudgetModel.list_with_spending(user_id, month_str)
    for row in budgets:
        if row["category_id"] == category_id:
            enriched = enrich_budget_row(row)
            if enriched["alert_level"] in ("warning", "exceeded"):
                return enriched
    return None


@transactions_bp.route("/categories", methods=["GET"])
@login_required_api
def list_categories():
    user_id = current_user_id()
    cat_type = request.args.get("type")
    categories = CategoryModel.list_for_user(user_id, cat_type=cat_type)
    return jsonify({"categories": categories}), 200


@transactions_bp.route("/categories", methods=["POST"])
@login_required_api
def create_category():
    user_id = current_user_id()
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    cat_type = (data.get("type") or "").strip().lower()
    color = (data.get("color") or "#2563EB").strip()

    if len(name) < 2 or len(name) > 80:
        return jsonify({"error": "Category name must be between 2 and 80 characters."}), 400
    if cat_type not in VALID_TX_TYPES:
        return jsonify({"error": "Category type must be 'income' or 'expense'."}), 400

    category = CategoryModel.create_custom(user_id, name, cat_type, color)
    return jsonify({"message": "Category created.", "category": category}), 201


@transactions_bp.route("/transactions", methods=["GET"])
@login_required_api
def list_transactions():
    user_id = current_user_id()
    filters = {
        "type": request.args.get("type"),
        "category_id": request.args.get("category_id"),
        "start_date": request.args.get("start_date"),
        "end_date": request.args.get("end_date"),
        "search": (request.args.get("search") or "").strip(),
    }

    rows = TransactionModel.list_for_user(user_id, filters=filters)
    items = [_serialize_transaction(r) for r in rows]
    total_income = round(sum(item["amount"] for item in items if item["type"] == "income"), 2)
    total_expenses = round(sum(item["amount"] for item in items if item["type"] == "expense"), 2)

    return jsonify({
        "transactions": items,
        "summary": {
            "count": len(items),
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_balance": round(total_income - total_expenses, 2),
        },
    }), 200


@transactions_bp.route("/transactions", methods=["POST"])
@login_required_api
def create_transaction():
    user_id = current_user_id()
    data = request.get_json(silent=True) or {}

    tx_type = (data.get("type") or "").strip().lower()
    if tx_type not in VALID_TX_TYPES:
        return jsonify({"error": "Transaction type must be 'income' or 'expense'."}), 400

    try:
        category_id = int(data.get("category_id"))
    except (TypeError, ValueError):
        return jsonify({"error": "Please select a valid category."}), 400

    category = CategoryModel.find_accessible(category_id, user_id)
    if not category or category["type"] != tx_type:
        return jsonify({"error": "Selected category does not match transaction type."}), 400

    amount, err = parse_positive_amount(data.get("amount"))
    if err:
        return jsonify({"error": err}), 400

    description = (data.get("description") or "").strip()
    if len(description) < 2 or len(description) > 255:
        return jsonify({"error": "Description must be between 2 and 255 characters."}), 400

    tx_date = parse_iso_date(data.get("transaction_date"))
    if not tx_date:
        return jsonify({"error": "Please provide a valid date (YYYY-MM-DD)."}), 400

    payment_method = (data.get("payment_method") or "UPI / Bank").strip()[:40]

    created = TransactionModel.create(
        user_id=user_id,
        category_id=category_id,
        tx_type=tx_type,
        amount=amount,
        description=description,
        transaction_date=tx_date,
        payment_method=payment_method,
    )

    budget_alert = None
    if tx_type == "expense":
        budget_alert = _check_category_budget_alert(user_id, category_id, tx_date)

    return jsonify({
        "message": "Transaction added successfully.",
        "transaction": _serialize_transaction(created),
        "budget_alert": budget_alert,
    }), 201


@transactions_bp.route("/transactions/<int:tx_id>", methods=["PUT"])
@login_required_api
def update_transaction(tx_id):
    user_id = current_user_id()
    existing = TransactionModel.find_by_id(tx_id, user_id)
    if not existing:
        return jsonify({"error": "Transaction not found."}), 404

    data = request.get_json(silent=True) or {}
    tx_type = (data.get("type") or existing["type"]).strip().lower()
    if tx_type not in VALID_TX_TYPES:
        return jsonify({"error": "Transaction type must be 'income' or 'expense'."}), 400

    try:
        category_id = int(data.get("category_id"))
    except (TypeError, ValueError):
        return jsonify({"error": "Please select a valid category."}), 400

    category = CategoryModel.find_accessible(category_id, user_id)
    if not category or category["type"] != tx_type:
        return jsonify({"error": "Selected category does not match transaction type."}), 400

    amount, err = parse_positive_amount(data.get("amount"))
    if err:
        return jsonify({"error": err}), 400

    description = (data.get("description") or "").strip()
    if len(description) < 2 or len(description) > 255:
        return jsonify({"error": "Description must be between 2 and 255 characters."}), 400

    tx_date = parse_iso_date(data.get("transaction_date"))
    if not tx_date:
        return jsonify({"error": "Please provide a valid date (YYYY-MM-DD)."}), 400

    payment_method = (data.get("payment_method") or "UPI / Bank").strip()[:40]

    updated = TransactionModel.update(
        transaction_id=tx_id,
        user_id=user_id,
        category_id=category_id,
        tx_type=tx_type,
        amount=amount,
        description=description,
        transaction_date=tx_date,
        payment_method=payment_method,
    )

    budget_alert = None
    if tx_type == "expense":
        budget_alert = _check_category_budget_alert(user_id, category_id, tx_date)

    return jsonify({
        "message": "Transaction updated successfully.",
        "transaction": _serialize_transaction(updated),
        "budget_alert": budget_alert,
    }), 200


@transactions_bp.route("/transactions/<int:tx_id>", methods=["DELETE"])
@login_required_api
def delete_transaction(tx_id):
    user_id = current_user_id()
    deleted = TransactionModel.delete(tx_id, user_id)
    if not deleted:
        return jsonify({"error": "Transaction not found."}), 404
    return jsonify({"message": "Transaction deleted successfully."}), 200
