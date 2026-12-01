"""Monthly Financial Reports & PDF Export REST API routes."""

from datetime import date
from io import BytesIO
from flask import Blueprint, jsonify, request, send_file
from backend.models import BudgetModel, TransactionModel, UserModel, month_bounds
from backend.utils.auth_helpers import current_user_id, login_required_api
from backend.utils.calculations import enrich_budget_row
from backend.utils.pdf_generator import build_monthly_report_pdf
from backend.utils.validators import is_valid_month, parse_iso_date

reports_bp = Blueprint("reports", __name__, url_prefix="/api/reports")


def _resolve_report_range():
    """Parse ?month=YYYY-MM or ?start_date=...&end_date=... into (start_str, end_str, budget_month)."""
    month_param = (request.args.get("month") or "").strip()
    start_param = (request.args.get("start_date") or "").strip()
    end_param = (request.args.get("end_date") or "").strip()

    if start_param or end_param:
        start_dt = parse_iso_date(start_param)
        end_dt = parse_iso_date(end_param)
        if not start_dt or not end_dt:
            return None, None, None, "Both start_date and end_date must be valid YYYY-MM-DD dates."
        if start_dt > end_dt:
            return None, None, None, "Start date cannot be after end date."
        budget_month = start_dt.strftime("%Y-%m") if start_dt.strftime("%Y-%m") == end_dt.strftime("%Y-%m") else None
        return start_dt.strftime("%Y-%m-%d"), end_dt.strftime("%Y-%m-%d"), budget_month, None

    target_month = month_param or date.today().strftime("%Y-%m")
    if not is_valid_month(target_month):
        return None, None, None, "Invalid month format. Expected YYYY-MM."
    start_str, end_str = month_bounds(target_month)
    return start_str, end_str, target_month, None


def _build_report_payload(user_id, start_str, end_str, budget_month):
    totals = TransactionModel.get_totals(user_id, start_date=start_str, end_date=end_str)
    total_income = totals["total_income"]
    total_expenses = totals["total_expenses"]
    net_savings = round(total_income - total_expenses, 2)
    savings_rate = round((net_savings / total_income) * 100, 1) if total_income > 0 else 0.0

    raw_cats = TransactionModel.get_expense_by_category(user_id, start_date=start_str, end_date=end_str)
    category_breakdown = []
    for row in raw_cats:
        amt = round(float(row["total_amount"]), 2)
        share = round((amt / total_expenses) * 100, 1) if total_expenses > 0 else 0.0
        category_breakdown.append({
            "category_id": row["category_id"],
            "category_name": row["category_name"],
            "color": row["color"],
            "total_amount": amt,
            "transaction_count": int(row["transaction_count"]),
            "share_percent": share,
        })

    budgets = []
    if budget_month:
        budgets = [enrich_budget_row(b) for b in BudgetModel.list_with_spending(user_id, budget_month)]

    tx_rows = TransactionModel.list_for_user(
        user_id,
        filters={"start_date": start_str, "end_date": end_str},
    )
    transactions = [
        {
            "id": r["id"],
            "type": r["type"],
            "category_name": r["category_name"],
            "description": r["description"],
            "amount": round(float(r["amount"]), 2),
            "payment_method": r["payment_method"],
            "transaction_date": (
                r["transaction_date"].strftime("%Y-%m-%d")
                if hasattr(r["transaction_date"], "strftime")
                else str(r["transaction_date"])
            ),
        }
        for r in tx_rows
    ]

    return {
        "start_date": start_str,
        "end_date": end_str,
        "budget_month": budget_month,
        "summary": {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_savings": net_savings,
            "savings_rate": savings_rate,
            "transaction_count": len(transactions),
        },
        "category_breakdown": category_breakdown,
        "budgets": budgets,
        "transactions": transactions,
    }


@reports_bp.route("/monthly", methods=["GET"])
@login_required_api
def get_monthly_report():
    user_id = current_user_id()
    start_str, end_str, budget_month, err = _resolve_report_range()
    if err:
        return jsonify({"error": err}), 400

    payload = _build_report_payload(user_id, start_str, end_str, budget_month)
    return jsonify(payload), 200


@reports_bp.route("/monthly/pdf", methods=["GET"])
@login_required_api
def export_monthly_report_pdf():
    user_id = current_user_id()
    start_str, end_str, budget_month, err = _resolve_report_range()
    if err:
        return jsonify({"error": err}), 400

    user = UserModel.find_by_id(user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404

    report_data = _build_report_payload(user_id, start_str, end_str, budget_month)
    pdf_bytes = build_monthly_report_pdf(user, report_data)

    filename = f"financial_report_{start_str}_to_{end_str}.pdf"
    return send_file(
        BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )
