"""Integration tests for authentication, user isolation, CRUD, alerts, goals, and PDF export."""

from datetime import date, timedelta


def register_and_login(client, email="alice@example.com", password="Password123", name="Alice"):
    res = client.post(
        "/api/auth/register",
        json={
            "full_name": name,
            "email": email,
            "password": password,
            "user_type": "student",
            "currency": "INR",
        },
    )
    assert res.status_code == 201
    return res.get_json()["user"]


def test_unauthenticated_api_returns_401(client):
    res = client.get("/api/dashboard")
    assert res.status_code == 401


def test_auth_register_login_logout_flow(client):
    user = register_and_login(client, email="student@example.com")
    assert user["email"] == "student@example.com"

    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.get_json()["user"]["full_name"] == "Alice"

    out = client.post("/api/auth/logout")
    assert out.status_code == 200
    assert client.get("/api/auth/me").status_code == 401

    bad = client.post("/api/auth/login", json={"email": "student@example.com", "password": "wrong"})
    assert bad.status_code == 401

    good = client.post("/api/auth/login", json={"email": "student@example.com", "password": "Password123"})
    assert good.status_code == 200


def test_transactions_budgets_alerts_and_dashboard(client):
    register_and_login(client)
    cur_month = date.today().strftime("%Y-%m")
    today_str = date.today().strftime("%Y-%m-%d")

    cats = client.get("/api/categories").get_json()["categories"]
    salary_cat = next(c for c in cats if c["name"] == "Salary")
    food_cat = next(c for c in cats if c["name"] == "Food & Groceries")

    # Set Food budget to 1000
    b_res = client.post(
        "/api/budgets",
        json={"category_id": food_cat["id"], "budget_month": cur_month, "monthly_limit": 1000},
    )
    assert b_res.status_code == 201

    # Add income 5000
    inc = client.post(
        "/api/transactions",
        json={
            "type": "income",
            "category_id": salary_cat["id"],
            "amount": 5000,
            "description": "Monthly Stipend",
            "transaction_date": today_str,
        },
    )
    assert inc.status_code == 201

    # Add 850 expense -> triggers 80%+ warning alert
    exp1 = client.post(
        "/api/transactions",
        json={
            "type": "expense",
            "category_id": food_cat["id"],
            "amount": 850,
            "description": "Groceries",
            "transaction_date": today_str,
        },
    )
    assert exp1.status_code == 201
    assert exp1.get_json()["budget_alert"]["alert_level"] == "warning"

    # Add 250 expense -> 1100 / 1000 -> triggers exceeded alert
    exp2 = client.post(
        "/api/transactions",
        json={
            "type": "expense",
            "category_id": food_cat["id"],
            "amount": 250,
            "description": "Dinner",
            "transaction_date": today_str,
        },
    )
    assert exp2.status_code == 201
    assert exp2.get_json()["budget_alert"]["alert_level"] == "exceeded"

    # Edit exp2 to 100 and delete exp2
    exp2_id = exp2.get_json()["transaction"]["id"]
    upd = client.put(
        f"/api/transactions/{exp2_id}",
        json={
            "type": "expense",
            "category_id": food_cat["id"],
            "amount": 100,
            "description": "Snack",
            "transaction_date": today_str,
        },
    )
    assert upd.status_code == 200
    assert upd.get_json()["transaction"]["amount"] == 100.0

    # Dashboard aggregates reflect current totals
    dash = client.get(f"/api/dashboard?month={cur_month}").get_json()
    assert dash["kpis"]["total_income"] == 5000.0
    assert dash["kpis"]["total_expenses"] == 950.0
    assert dash["kpis"]["remaining_budget"] == 50.0
    assert len(dash["budget_alerts"]) == 1

    # Delete transaction
    del_res = client.delete(f"/api/transactions/{exp2_id}")
    assert del_res.status_code == 200


def test_user_data_isolation(client):
    # User A creates a transaction and savings goal
    register_and_login(client, email="usera@example.com", name="User A")
    cats = client.get("/api/categories").get_json()["categories"]
    food_cat = next(c for c in cats if c["name"] == "Food & Groceries")

    tx_a = client.post(
        "/api/transactions",
        json={
            "type": "expense",
            "category_id": food_cat["id"],
            "amount": 300,
            "description": "User A lunch",
            "transaction_date": date.today().strftime("%Y-%m-%d"),
        },
    ).get_json()["transaction"]

    goal_a = client.post(
        "/api/savings-goals",
        json={
            "title": "User A Goal",
            "target_amount": 10000,
            "current_amount": 1000,
            "deadline": (date.today() + timedelta(days=60)).strftime("%Y-%m-%d"),
        },
    ).get_json()["goal"]

    client.post("/api/auth/logout")

    # User B logs in and must NOT see or mutate User A's records
    register_and_login(client, email="userb@example.com", name="User B")
    assert client.get("/api/transactions").get_json()["transactions"] == []
    assert client.get("/api/savings-goals").get_json()["goals"] == []
    assert client.delete(f"/api/transactions/{tx_a['id']}").status_code == 404
    assert client.delete(f"/api/savings-goals/{goal_a['id']}").status_code == 404


def test_savings_goals_literacy_and_pdf_report(client):
    register_and_login(client)
    deadline = (date.today() + timedelta(days=60)).strftime("%Y-%m-%d")

    goal_res = client.post(
        "/api/savings-goals",
        json={
            "title": "Emergency Fund",
            "target_amount": 6000,
            "current_amount": 0,
            "deadline": deadline,
        },
    )
    assert goal_res.status_code == 201
    goal = goal_res.get_json()["goal"]
    assert goal["required_daily"] == 100.0
    assert goal["required_monthly"] == 3000.0

    contrib = client.post(f"/api/savings-goals/{goal['id']}/contribute", json={"amount": 6000})
    assert contrib.status_code == 200
    assert contrib.get_json()["goal"]["schedule_status"] == "completed"

    lit = client.get("/api/literacy")
    assert lit.status_code == 200
    assert len(lit.get_json()["articles"]) >= 1
    assert len(lit.get_json()["tips"]) >= 1

    cur_month = date.today().strftime("%Y-%m")
    today_str = date.today().strftime("%Y-%m-%d")
    cats = client.get("/api/categories").get_json()["categories"]
    food_cat = next(c for c in cats if c["name"] == "Food & Groceries")
    client.post(
        "/api/budgets",
        json={"category_id": food_cat["id"], "budget_month": cur_month, "monthly_limit": 2000},
    )
    client.post(
        "/api/transactions",
        json={
            "type": "expense",
            "category_id": food_cat["id"],
            "amount": 1650,
            "description": "Monthly Groceries",
            "transaction_date": today_str,
        },
    )

    rep = client.get(f"/api/reports/monthly?month={cur_month}")
    assert rep.status_code == 200
    assert rep.get_json()["summary"]["total_expenses"] == 1650.0

    pdf = client.get(f"/api/reports/monthly/pdf?month={cur_month}")
    assert pdf.status_code == 200
    assert pdf.mimetype == "application/pdf"
    assert pdf.data.startswith(b"%PDF")


def test_html_pages_render_cleanly(client):
    # Public pages
    assert client.get("/login").status_code == 200
    assert client.get("/register").status_code == 200

    # Protected page redirects to /login when unauthenticated
    unauth = client.get("/dashboard")
    assert unauth.status_code == 302
    assert "/login" in unauth.headers["Location"]

    # Authenticated pages render HTTP 200
    register_and_login(client, email="pages@example.com")
    for route in ["/dashboard", "/transactions", "/budgets", "/savings", "/literacy", "/reports"]:
        resp = client.get(route)
        assert resp.status_code == 200
        assert b"Smart Finance" in resp.data


def test_db_connection_error_returns_safe_503():
    from app import create_app
    from backend.db import DatabaseConnectionError
    from config import TestConfig

    def failing_connect(_app):
        raise DatabaseConnectionError(
            "MySQL authentication failed (1045) for user 'root' at 'localhost:3306'."
        )

    broken_app = create_app(TestConfig, db_connect=failing_connect)
    broken_client = broken_app.test_client()
    resp = broken_client.post(
        "/api/auth/login",
        json={"email": "demo@smartfinance.local", "password": "Demo@1234"},
    )
    assert resp.status_code == 503
    body = resp.get_json()
    assert "1045" in body["error"]
    assert "Demo@1234" not in body["error"]


