"""Database models and user-scoped data access layer for MySQL."""

from datetime import date, datetime
from calendar import monthrange
from backend.db import execute_query, query_all, query_one


def month_bounds(month_str):
    """Return (start_date_str, end_date_str) for a 'YYYY-MM' month string."""
    year, month = map(int, month_str.split("-"))
    last_day = monthrange(year, month)[1]
    return f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last_day:02d}"


class UserModel:
    """Data access methods for the users table."""

    @staticmethod
    def find_by_email(email):
        return query_one(
            "SELECT id, full_name, email, password_hash, user_type, currency, created_at "
            "FROM users WHERE email = %s",
            (email,),
        )

    @staticmethod
    def find_by_id(user_id):
        return query_one(
            "SELECT id, full_name, email, user_type, currency, created_at "
            "FROM users WHERE id = %s",
            (user_id,),
        )

    @staticmethod
    def create(full_name, email, password_hash, user_type="citizen", currency="INR"):
        _, new_id = execute_query(
            """
            INSERT INTO users (full_name, email, password_hash, user_type, currency)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (full_name, email, password_hash, user_type, currency),
        )
        return UserModel.find_by_id(new_id)


class CategoryModel:
    """Data access methods for income and expense categories."""

    @staticmethod
    def list_for_user(user_id, cat_type=None):
        sql = (
            "SELECT id, user_id, name, type, color FROM categories "
            "WHERE (user_id IS NULL OR user_id = %s)"
        )
        params = [user_id]
        if cat_type in ("income", "expense"):
            sql += " AND type = %s"
            params.append(cat_type)
        sql += " ORDER BY type ASC, user_id IS NOT NULL ASC, name ASC"
        return query_all(sql, tuple(params))

    @staticmethod
    def find_accessible(category_id, user_id):
        return query_one(
            "SELECT id, user_id, name, type, color FROM categories "
            "WHERE id = %s AND (user_id IS NULL OR user_id = %s)",
            (category_id, user_id),
        )

    @staticmethod
    def create_custom(user_id, name, cat_type, color="#2563EB"):
        _, new_id = execute_query(
            "INSERT INTO categories (user_id, name, type, color) VALUES (%s, %s, %s, %s)",
            (user_id, name, cat_type, color),
        )
        return CategoryModel.find_accessible(new_id, user_id)


class TransactionModel:
    """Data access methods for user-owned income and expense transactions."""

    @staticmethod
    def list_for_user(user_id, filters=None, limit=None):
        filters = filters or {}
        sql = """
            SELECT
                t.id, t.user_id, t.category_id, t.type, t.amount,
                t.description, t.transaction_date, t.payment_method,
                t.created_at, c.name AS category_name, c.color AS category_color
            FROM transactions t
            INNER JOIN categories c ON c.id = t.category_id
            WHERE t.user_id = %s
        """
        params = [user_id]

        if filters.get("type") in ("income", "expense"):
            sql += " AND t.type = %s"
            params.append(filters["type"])

        if filters.get("category_id"):
            sql += " AND t.category_id = %s"
            params.append(int(filters["category_id"]))

        if filters.get("start_date"):
            sql += " AND t.transaction_date >= %s"
            params.append(filters["start_date"])

        if filters.get("end_date"):
            sql += " AND t.transaction_date <= %s"
            params.append(filters["end_date"])

        if filters.get("search"):
            like_term = f"%{filters['search']}%"
            sql += " AND (t.description LIKE %s OR c.name LIKE %s OR t.payment_method LIKE %s)"
            params.extend([like_term, like_term, like_term])

        sql += " ORDER BY t.transaction_date DESC, t.id DESC"
        if limit:
            sql += " LIMIT %s"
            params.append(int(limit))

        return query_all(sql, tuple(params))

    @staticmethod
    def find_by_id(transaction_id, user_id):
        return query_one(
            """
            SELECT
                t.id, t.user_id, t.category_id, t.type, t.amount,
                t.description, t.transaction_date, t.payment_method,
                c.name AS category_name, c.color AS category_color
            FROM transactions t
            INNER JOIN categories c ON c.id = t.category_id
            WHERE t.id = %s AND t.user_id = %s
            """,
            (transaction_id, user_id),
        )

    @staticmethod
    def create(user_id, category_id, tx_type, amount, description, transaction_date, payment_method):
        _, new_id = execute_query(
            """
            INSERT INTO transactions
                (user_id, category_id, type, amount, description, transaction_date, payment_method)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (user_id, category_id, tx_type, amount, description, transaction_date, payment_method),
        )
        return TransactionModel.find_by_id(new_id, user_id)

    @staticmethod
    def update(transaction_id, user_id, category_id, tx_type, amount, description, transaction_date, payment_method):
        rowcount, _ = execute_query(
            """
            UPDATE transactions
            SET category_id = %s,
                type = %s,
                amount = %s,
                description = %s,
                transaction_date = %s,
                payment_method = %s
            WHERE id = %s AND user_id = %s
            """,
            (category_id, tx_type, amount, description, transaction_date, payment_method, transaction_id, user_id),
        )
        if rowcount == 0:
            return None
        return TransactionModel.find_by_id(transaction_id, user_id)

    @staticmethod
    def delete(transaction_id, user_id):
        rowcount, _ = execute_query(
            "DELETE FROM transactions WHERE id = %s AND user_id = %s",
            (transaction_id, user_id),
        )
        return rowcount > 0

    @staticmethod
    def get_totals(user_id, start_date=None, end_date=None):
        sql = """
            SELECT
                COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) AS total_income,
                COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) AS total_expenses
            FROM transactions
            WHERE user_id = %s
        """
        params = [user_id]
        if start_date:
            sql += " AND transaction_date >= %s"
            params.append(start_date)
        if end_date:
            sql += " AND transaction_date <= %s"
            params.append(end_date)
        row = query_one(sql, tuple(params)) or {}
        return {
            "total_income": float(row.get("total_income") or 0),
            "total_expenses": float(row.get("total_expenses") or 0),
        }

    @staticmethod
    def get_expense_by_category(user_id, start_date=None, end_date=None):
        sql = """
            SELECT
                c.id AS category_id,
                c.name AS category_name,
                c.color AS color,
                COALESCE(SUM(t.amount), 0) AS total_amount,
                COUNT(t.id) AS transaction_count
            FROM transactions t
            INNER JOIN categories c ON c.id = t.category_id
            WHERE t.user_id = %s AND t.type = 'expense'
        """
        params = [user_id]
        if start_date:
            sql += " AND t.transaction_date >= %s"
            params.append(start_date)
        if end_date:
            sql += " AND t.transaction_date <= %s"
            params.append(end_date)
        sql += " GROUP BY c.id, c.name, c.color ORDER BY total_amount DESC"
        return query_all(sql, tuple(params))

    @staticmethod
    def get_monthly_income_vs_expense(user_id, months=6):
        """Return monthly aggregated income & expenses for the last N months."""
        today = date.today()
        month_keys = []
        for offset in range(months - 1, -1, -1):
            y = today.year
            m = today.month - offset
            while m <= 0:
                m += 12
                y -= 1
            month_keys.append(f"{y:04d}-{m:02d}")

        start_date, _ = month_bounds(month_keys[0])
        _, end_date = month_bounds(month_keys[-1])

        rows = query_all(
            """
            SELECT
                DATE_FORMAT(transaction_date, '%%Y-%%m') AS month_key,
                COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) AS income,
                COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) AS expense
            FROM transactions
            WHERE user_id = %s AND transaction_date >= %s AND transaction_date <= %s
            GROUP BY DATE_FORMAT(transaction_date, '%%Y-%%m')
            ORDER BY month_key ASC
            """,
            (user_id, start_date, end_date),
        )
        by_month = {r["month_key"]: r for r in rows}

        series = []
        for key in month_keys:
            dt = datetime.strptime(key, "%Y-%m")
            entry = by_month.get(key, {})
            series.append({
                "month": key,
                "label": dt.strftime("%b %Y"),
                "income": float(entry.get("income") or 0),
                "expense": float(entry.get("expense") or 0),
            })
        return series


class BudgetModel:
    """Data access methods for monthly category budgets."""

    @staticmethod
    def list_with_spending(user_id, budget_month):
        start_date, end_date = month_bounds(budget_month)
        return query_all(
            """
            SELECT
                b.id,
                b.user_id,
                b.category_id,
                b.budget_month,
                b.monthly_limit,
                c.name AS category_name,
                c.color AS category_color,
                COALESCE(SUM(t.amount), 0) AS spent_amount
            FROM budgets b
            INNER JOIN categories c ON c.id = b.category_id
            LEFT JOIN transactions t
                ON t.user_id = b.user_id
                AND t.category_id = b.category_id
                AND t.type = 'expense'
                AND t.transaction_date >= %s
                AND t.transaction_date <= %s
            WHERE b.user_id = %s AND b.budget_month = %s
            GROUP BY b.id, b.user_id, b.category_id, b.budget_month, b.monthly_limit, c.name, c.color
            ORDER BY c.name ASC
            """,
            (start_date, end_date, user_id, budget_month),
        )

    @staticmethod
    def find_by_id(budget_id, user_id):
        return query_one(
            """
            SELECT b.id, b.user_id, b.category_id, b.budget_month, b.monthly_limit,
                   c.name AS category_name, c.color AS category_color
            FROM budgets b
            INNER JOIN categories c ON c.id = b.category_id
            WHERE b.id = %s AND b.user_id = %s
            """,
            (budget_id, user_id),
        )

    @staticmethod
    def upsert(user_id, category_id, budget_month, monthly_limit):
        existing = query_one(
            """
            SELECT id FROM budgets
            WHERE user_id = %s AND category_id = %s AND budget_month = %s
            """,
            (user_id, category_id, budget_month),
        )
        if existing:
            execute_query(
                "UPDATE budgets SET monthly_limit = %s WHERE id = %s AND user_id = %s",
                (monthly_limit, existing["id"], user_id),
            )
            return BudgetModel.find_by_id(existing["id"], user_id)

        _, new_id = execute_query(
            """
            INSERT INTO budgets (user_id, category_id, budget_month, monthly_limit)
            VALUES (%s, %s, %s, %s)
            """,
            (user_id, category_id, budget_month, monthly_limit),
        )
        return BudgetModel.find_by_id(new_id, user_id)

    @staticmethod
    def update_limit(budget_id, user_id, monthly_limit):
        rowcount, _ = execute_query(
            "UPDATE budgets SET monthly_limit = %s WHERE id = %s AND user_id = %s",
            (monthly_limit, budget_id, user_id),
        )
        if rowcount == 0:
            return None
        return BudgetModel.find_by_id(budget_id, user_id)

    @staticmethod
    def delete(budget_id, user_id):
        rowcount, _ = execute_query(
            "DELETE FROM budgets WHERE id = %s AND user_id = %s",
            (budget_id, user_id),
        )
        return rowcount > 0


class SavingsGoalModel:
    """Data access methods for user savings goals."""

    @staticmethod
    def list_for_user(user_id):
        return query_all(
            """
            SELECT id, user_id, title, target_amount, current_amount,
                   deadline, notes, status, created_at
            FROM savings_goals
            WHERE user_id = %s
            ORDER BY status ASC, deadline ASC, id DESC
            """,
            (user_id,),
        )

    @staticmethod
    def find_by_id(goal_id, user_id):
        return query_one(
            """
            SELECT id, user_id, title, target_amount, current_amount,
                   deadline, notes, status, created_at
            FROM savings_goals
            WHERE id = %s AND user_id = %s
            """,
            (goal_id, user_id),
        )

    @staticmethod
    def create(user_id, title, target_amount, current_amount, deadline, notes=""):
        status = "completed" if float(current_amount) >= float(target_amount) else "active"
        _, new_id = execute_query(
            """
            INSERT INTO savings_goals
                (user_id, title, target_amount, current_amount, deadline, notes, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (user_id, title, target_amount, current_amount, deadline, notes, status),
        )
        return SavingsGoalModel.find_by_id(new_id, user_id)

    @staticmethod
    def update(goal_id, user_id, title, target_amount, current_amount, deadline, notes=""):
        status = "completed" if float(current_amount) >= float(target_amount) else "active"
        rowcount, _ = execute_query(
            """
            UPDATE savings_goals
            SET title = %s,
                target_amount = %s,
                current_amount = %s,
                deadline = %s,
                notes = %s,
                status = %s
            WHERE id = %s AND user_id = %s
            """,
            (title, target_amount, current_amount, deadline, notes, status, goal_id, user_id),
        )
        if rowcount == 0:
            return None
        return SavingsGoalModel.find_by_id(goal_id, user_id)

    @staticmethod
    def add_contribution(goal_id, user_id, amount):
        goal = SavingsGoalModel.find_by_id(goal_id, user_id)
        if not goal:
            return None
        new_amount = round(float(goal["current_amount"]) + float(amount), 2)
        status = "completed" if new_amount >= float(goal["target_amount"]) else "active"
        execute_query(
            """
            UPDATE savings_goals
            SET current_amount = %s, status = %s
            WHERE id = %s AND user_id = %s
            """,
            (new_amount, status, goal_id, user_id),
        )
        return SavingsGoalModel.find_by_id(goal_id, user_id)

    @staticmethod
    def delete(goal_id, user_id):
        rowcount, _ = execute_query(
            "DELETE FROM savings_goals WHERE id = %s AND user_id = %s",
            (goal_id, user_id),
        )
        return rowcount > 0


class LiteracyModel:
    """Data access methods for educational financial literacy articles & tips."""

    @staticmethod
    def list_articles(category=None, search=None):
        sql = "SELECT id, title, category, audience, read_time, summary, content FROM literacy_articles WHERE 1=1"
        params = []
        if category and category != "All":
            sql += " AND category = %s"
            params.append(category)
        if search:
            like = f"%{search}%"
            sql += " AND (title LIKE %s OR summary LIKE %s OR content LIKE %s)"
            params.extend([like, like, like])
        sql += " ORDER BY id ASC"
        return query_all(sql, tuple(params))

    @staticmethod
    def list_tips(audience=None):
        sql = "SELECT id, title, audience, impact_level, tip_text FROM saving_tips WHERE 1=1"
        params = []
        if audience and audience != "All":
            sql += " AND audience LIKE %s"
            params.append(f"%{audience}%")
        sql += " ORDER BY id ASC"
        return query_all(sql, tuple(params))
