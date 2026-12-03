"""Flask application factory and entry point."""

import os
from flask import Flask, jsonify, render_template, request
from werkzeug.middleware.proxy_fix import ProxyFix
from config import Config
from backend.db import DatabaseConnectionError, get_db_connection
from backend.models import UserModel
from backend.routes.auth import auth_bp
from backend.routes.budgets import budgets_bp
from backend.routes.dashboard import dashboard_bp
from backend.routes.literacy import literacy_bp
from backend.routes.pages import pages_bp
from backend.routes.reports import reports_bp
from backend.routes.savings import savings_bp
from backend.routes.transactions import transactions_bp
from backend.utils.auth_helpers import current_user_id

CURRENCY_SYMBOLS = {
    "INR": "₹",
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
}


def create_app(config_class=Config, db_connect=None):
    """Create and configure the Flask application."""
    base_dir = os.path.abspath(os.path.dirname(__file__))
    app = Flask(
        __name__,
        template_folder=os.path.join(base_dir, "templates"),
        static_folder=os.path.join(base_dir, "static"),
    )
    app.config.from_object(config_class)
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    if db_connect is not None:
        app.extensions["db_connect"] = db_connect

    @app.route("/health")
    def health_check():
        return jsonify({"status": "ok"}), 200

    app.extensions["db_initialized"] = False

    @app.before_request
    def ensure_database_initialized():
        """Automatically create missing tables and seed data on first cloud request."""
        if app.config.get("TESTING") or app.extensions.get("db_initialized"):
            return
        if request.path == "/health" or request.path.startswith("/static/"):
            return
        try:
            with get_db_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SHOW TABLES LIKE 'users'")
                    if cursor.fetchone() is None:
                        from database.init_db import execute_sql_file, seed_demo_user

                        db_dir = os.path.join(base_dir, "database")
                        db_name = app.config.get("DB_NAME", "finance_db")
                        execute_sql_file(cursor, os.path.join(db_dir, "schema.sql"), target_db=db_name)
                        execute_sql_file(cursor, os.path.join(db_dir, "seed_data.sql"), target_db=db_name)
                        seed_demo_user(cursor)
            app.extensions["db_initialized"] = True
        except DatabaseConnectionError:
            raise
        except Exception as exc:
            app.logger.warning("Auto DB initialization skipped: %s", exc)

    # Register blueprints
    app.register_blueprint(pages_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(budgets_bp)
    app.register_blueprint(savings_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(literacy_bp)

    @app.context_processor
    def inject_user_context():
        uid = current_user_id()
        user = None
        if uid:
            try:
                user = UserModel.find_by_id(uid)
            except Exception:
                user = None
        currency_code = user["currency"] if user else "INR"
        return {
            "current_user": user,
            "currency_code": currency_code,
            "currency_symbol": CURRENCY_SYMBOLS.get(currency_code, "₹"),
        }

    @app.errorhandler(404)
    def handle_not_found(err):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Requested resource not found."}), 404
        return render_template("login.html"), 404

    @app.errorhandler(DatabaseConnectionError)
    def handle_db_error(err):
        app.logger.error("Database connection error: %s", err)
        if request.path.startswith("/api/"):
            return jsonify({"error": str(err)}), 503
        return render_template("login.html"), 503

    @app.errorhandler(500)
    def handle_server_error(err):
        if request.path.startswith("/api/"):
            return jsonify({"error": "An unexpected server error occurred."}), 500
        return jsonify({"error": "Internal server error."}), 500

    return app


app = create_app()

if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "0.0.0.0")
    port = int(os.environ.get("FLASK_PORT", 5000))
    app.run(host=host, port=port, debug=app.config.get("DEBUG", False))
