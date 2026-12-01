"""Savings Goals REST API routes with automatic savings calculations."""

from flask import Blueprint, jsonify, request
from backend.models import SavingsGoalModel
from backend.utils.auth_helpers import current_user_id, login_required_api
from backend.utils.calculations import enrich_savings_goal
from backend.utils.validators import parse_iso_date, parse_positive_amount

savings_bp = Blueprint("savings", __name__, url_prefix="/api/savings-goals")


@savings_bp.route("", methods=["GET"])
@login_required_api
def list_goals():
    user_id = current_user_id()
    rows = SavingsGoalModel.list_for_user(user_id)
    goals = [enrich_savings_goal(r) for r in rows]

    total_target = round(sum(g["target_amount"] for g in goals), 2)
    total_saved = round(sum(g["current_amount"] for g in goals), 2)
    total_required_monthly = round(
        sum(g["required_monthly"] for g in goals if g["schedule_status"] != "completed"),
        2,
    )

    return jsonify({
        "goals": goals,
        "summary": {
            "count": len(goals),
            "total_target": total_target,
            "total_saved": total_saved,
            "total_remaining": round(max(total_target - total_saved, 0.0), 2),
            "total_required_monthly": total_required_monthly,
        },
    }), 200


@savings_bp.route("", methods=["POST"])
@login_required_api
def create_goal():
    user_id = current_user_id()
    data = request.get_json(silent=True) or {}

    title = (data.get("title") or "").strip()
    if len(title) < 2 or len(title) > 140:
        return jsonify({"error": "Goal title must be between 2 and 140 characters."}), 400

    target_amount, err = parse_positive_amount(data.get("target_amount"))
    if err:
        return jsonify({"error": f"Target amount: {err}"}), 400

    current_amount, err = parse_positive_amount(data.get("current_amount", 0), allow_zero=True)
    if err:
        return jsonify({"error": f"Current saved amount: {err}"}), 400

    deadline = parse_iso_date(data.get("deadline"))
    if not deadline:
        return jsonify({"error": "Please provide a valid deadline date (YYYY-MM-DD)."}), 400

    notes = (data.get("notes") or "").strip()[:255]
    created = SavingsGoalModel.create(user_id, title, target_amount, current_amount, deadline, notes)

    return jsonify({
        "message": "Savings goal created successfully.",
        "goal": enrich_savings_goal(created),
    }), 201


@savings_bp.route("/<int:goal_id>", methods=["PUT"])
@login_required_api
def update_goal(goal_id):
    user_id = current_user_id()
    existing = SavingsGoalModel.find_by_id(goal_id, user_id)
    if not existing:
        return jsonify({"error": "Savings goal not found."}), 404

    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if len(title) < 2 or len(title) > 140:
        return jsonify({"error": "Goal title must be between 2 and 140 characters."}), 400

    target_amount, err = parse_positive_amount(data.get("target_amount"))
    if err:
        return jsonify({"error": f"Target amount: {err}"}), 400

    current_amount, err = parse_positive_amount(data.get("current_amount", 0), allow_zero=True)
    if err:
        return jsonify({"error": f"Current saved amount: {err}"}), 400

    deadline = parse_iso_date(data.get("deadline"))
    if not deadline:
        return jsonify({"error": "Please provide a valid deadline date (YYYY-MM-DD)."}), 400

    notes = (data.get("notes") or "").strip()[:255]
    updated = SavingsGoalModel.update(goal_id, user_id, title, target_amount, current_amount, deadline, notes)

    return jsonify({
        "message": "Savings goal updated successfully.",
        "goal": enrich_savings_goal(updated),
    }), 200


@savings_bp.route("/<int:goal_id>/contribute", methods=["POST"])
@login_required_api
def contribute_goal(goal_id):
    user_id = current_user_id()
    data = request.get_json(silent=True) or {}
    amount, err = parse_positive_amount(data.get("amount"))
    if err:
        return jsonify({"error": err}), 400

    updated = SavingsGoalModel.add_contribution(goal_id, user_id, amount)
    if not updated:
        return jsonify({"error": "Savings goal not found."}), 404

    return jsonify({
        "message": "Contribution added to your savings goal!",
        "goal": enrich_savings_goal(updated),
    }), 200


@savings_bp.route("/<int:goal_id>", methods=["DELETE"])
@login_required_api
def delete_goal(goal_id):
    user_id = current_user_id()
    if not SavingsGoalModel.delete(goal_id, user_id):
        return jsonify({"error": "Savings goal not found."}), 404
    return jsonify({"message": "Savings goal deleted successfully."}), 200
