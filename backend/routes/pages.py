"""HTML page routes for the web application."""

from flask import Blueprint, redirect, render_template, url_for
from backend.utils.auth_helpers import current_user_id, login_required_page

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def index():
    if current_user_id():
        return redirect(url_for("pages.dashboard_page"))
    return redirect(url_for("pages.login_page"))


@pages_bp.route("/login")
def login_page():
    if current_user_id():
        return redirect(url_for("pages.dashboard_page"))
    return render_template("login.html")


@pages_bp.route("/register")
def register_page():
    if current_user_id():
        return redirect(url_for("pages.dashboard_page"))
    return render_template("register.html")


@pages_bp.route("/dashboard")
@login_required_page
def dashboard_page():
    return render_template("dashboard.html", active_page="dashboard")


@pages_bp.route("/transactions")
@login_required_page
def transactions_page():
    return render_template("transactions.html", active_page="transactions")


@pages_bp.route("/budgets")
@login_required_page
def budgets_page():
    return render_template("budgets.html", active_page="budgets")


@pages_bp.route("/savings")
@login_required_page
def savings_page():
    return render_template("savings.html", active_page="savings")


@pages_bp.route("/literacy")
@login_required_page
def literacy_page():
    return render_template("literacy.html", active_page="literacy")


@pages_bp.route("/reports")
@login_required_page
def reports_page():
    return render_template("reports.html", active_page="reports")
