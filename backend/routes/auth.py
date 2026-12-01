"""Authentication REST API routes: register, login, logout, and session user."""

from flask import Blueprint, jsonify, request, session
from backend.models import UserModel
from backend.utils.auth_helpers import (
    current_user_id,
    hash_password,
    login_required_api,
    verify_password,
)
from backend.utils.validators import (
    VALID_CURRENCIES,
    VALID_USER_TYPES,
    validate_email,
    validate_password,
)

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _safe_user_payload(user):
    return {
        "id": user["id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "user_type": user["user_type"],
        "currency": user["currency"],
    }


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    email = validate_email(data.get("email"))
    password = data.get("password") or ""
    user_type = (data.get("user_type") or "citizen").strip().lower()
    currency = (data.get("currency") or "INR").strip().upper()

    if len(full_name) < 2 or len(full_name) > 120:
        return jsonify({"error": "Full name must be between 2 and 120 characters."}), 400
    if not email:
        return jsonify({"error": "Please enter a valid email address."}), 400

    ok_pw, pw_error = validate_password(password)
    if not ok_pw:
        return jsonify({"error": pw_error}), 400

    if user_type not in VALID_USER_TYPES:
        return jsonify({"error": "Please select a valid user profile type."}), 400
    if currency not in VALID_CURRENCIES:
        return jsonify({"error": "Please select a supported currency (INR, USD, EUR, GBP)."}), 400

    if UserModel.find_by_email(email):
        return jsonify({"error": "An account with this email already exists."}), 409

    pw_hash = hash_password(password)
    user = UserModel.create(full_name, email, pw_hash, user_type=user_type, currency=currency)

    session.clear()
    session["user_id"] = user["id"]
    session.permanent = True

    return jsonify({"message": "Registration successful.", "user": _safe_user_payload(user)}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = validate_email(data.get("email"))
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = UserModel.find_by_email(email)
    if not user or not verify_password(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    session.clear()
    session["user_id"] = user["id"]
    session.permanent = True

    return jsonify({"message": "Login successful.", "user": _safe_user_payload(user)}), 200


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully."}), 200


@auth_bp.route("/me", methods=["GET"])
@login_required_api
def get_me():
    user = UserModel.find_by_id(current_user_id())
    if not user:
        session.clear()
        return jsonify({"error": "User session is no longer valid."}), 401
    return jsonify({"user": _safe_user_payload(user)}), 200
