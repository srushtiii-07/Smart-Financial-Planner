"""Financial Literacy articles and money-saving tips REST API routes."""

from flask import Blueprint, jsonify, request
from backend.models import LiteracyModel
from backend.utils.auth_helpers import login_required_api

literacy_bp = Blueprint("literacy", __name__, url_prefix="/api/literacy")


@literacy_bp.route("", methods=["GET"])
@login_required_api
def get_literacy_content():
    category = (request.args.get("category") or "").strip()
    search = (request.args.get("search") or "").strip()
    audience = (request.args.get("audience") or "").strip()

    articles = LiteracyModel.list_articles(category=category, search=search)
    tips = LiteracyModel.list_tips(audience=audience)

    # Extract distinct categories from full list so filter pills stay complete
    all_articles = LiteracyModel.list_articles()
    categories = sorted({a["category"] for a in all_articles})

    return jsonify({
        "articles": articles,
        "categories": categories,
        "tips": tips,
    }), 200
