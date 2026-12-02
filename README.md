# Smart Financial Planner

🔗 **Project Link:** [View on GitHub](https://github.com/srushtiii-07/Smart-Financial-Planner)

## Smart Financial Literacy and Budget Planner for the Public

A full-stack, responsive web application built with **HTML, CSS, JavaScript, Chart.js, Python Flask, and MySQL** to help students, families, salaried employees, and everyday citizens manage personal finances, control monthly spending, reach savings goals, and build practical financial literacy.

---

## Key Features

- **Secure Authentication & User Isolation**: Registration and login with Werkzeug password hashing, HTTP-only session cookies, and strict `user_id` record isolation across all endpoints.
- **Interactive Dashboard**: Displays monthly total income, total expenses, total goal savings, remaining budget, Chart.js expense-by-category doughnut chart, 6-month income vs. expenses bar chart, recent transactions, savings goal progress, and live budget alert banners.
- **Income & Expense Management (CRUD)**: Add, edit, delete, categorize, search, and filter transactions by type, category, and date range.
- **Monthly Category Budgets & Smart Alerts**: Set monthly limits per expense category and receive automatic alerts when spending reaches **80% (Warning)** or **100%+ (Exceeded)**.
- **Savings Goals & Automatic Calculations**: Create goals with target amounts and deadlines, add deposits, and view automatically calculated **daily, weekly, and monthly savings needed**.
- **Financial Literacy Hub**: Beginner-friendly educational articles and actionable money-saving tips filterable by topic and audience (Students, Families, Salaried Employees, Everyone).
- **Monthly Financial Reports & PDF Export**: Filter statements by month or custom date range and export formatted PDF reports powered by `fpdf2`.

---

## Project Structure

```text
smart-financial-planner/
Γö£ΓöÇΓöÇ app.py                      # Flask app factory & entry point
Γö£ΓöÇΓöÇ config.py                   # Environment-based configuration
Γö£ΓöÇΓöÇ requirements.txt            # Python dependencies
Γö£ΓöÇΓöÇ .env.example                # Environment variable template (no hardcoded secrets)
Γö£ΓöÇΓöÇ README.md                   # Setup, run, and testing instructions
Γö£ΓöÇΓöÇ database/
Γöé   Γö£ΓöÇΓöÇ schema.sql              # MySQL database & table definitions
Γöé   Γö£ΓöÇΓöÇ seed_data.sql           # Default categories, literacy articles, saving tips
Γöé   ΓööΓöÇΓöÇ init_db.py              # Python DB initialization + demo user seeding script
Γö£ΓöÇΓöÇ backend/
Γöé   Γö£ΓöÇΓöÇ db.py                   # PyMySQL connection & query helpers
Γöé   Γö£ΓöÇΓöÇ models.py               # User-scoped data access models
Γöé   Γö£ΓöÇΓöÇ routes/                 # HTML page routes & REST API blueprints
Γöé   Γöé   Γö£ΓöÇΓöÇ auth.py
Γöé   Γöé   Γö£ΓöÇΓöÇ budgets.py
Γöé   Γöé   Γö£ΓöÇΓöÇ dashboard.py
Γöé   Γöé   Γö£ΓöÇΓöÇ literacy.py
Γöé   Γöé   Γö£ΓöÇΓöÇ pages.py
Γöé   Γöé   Γö£ΓöÇΓöÇ reports.py
Γöé   Γöé   Γö£ΓöÇΓöÇ savings.py
Γöé   Γöé   ΓööΓöÇΓöÇ transactions.py
Γöé   ΓööΓöÇΓöÇ utils/                  # Auth decorators, validators, calculations, PDF export
Γöé       Γö£ΓöÇΓöÇ auth_helpers.py
Γöé       Γö£ΓöÇΓöÇ calculations.py
Γöé       Γö£ΓöÇΓöÇ pdf_generator.py
Γöé       ΓööΓöÇΓöÇ validators.py
Γö£ΓöÇΓöÇ templates/                  # Responsive Jinja2 HTML templates
Γö£ΓöÇΓöÇ static/
Γöé   Γö£ΓöÇΓöÇ css/styles.css          # Responsive desktop & mobile stylesheet
Γöé   ΓööΓöÇΓöÇ js/                     # Modular frontend scripts & Chart.js integrations
ΓööΓöÇΓöÇ tests/                      # Automated unit & API integration tests
```

---

## Prerequisites

- **Python 3.10+** (tested on Python 3.14)
- **MySQL Server 8.0+** (or MariaDB 10.5+)

---

## Installation & Setup

### 1. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and update your MySQL credentials and secret key:

**Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**
```bash
cp .env.example .env
```

Edit `.env`:
```env
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=generate-a-long-random-secret-key
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=smart_finance_db
```

### 4. Initialize the MySQL Database & Sample Data

Make sure your MySQL service is running, then execute:

```bash
python database/init_db.py
```

This creates `smart_finance_db`, builds all tables from `database/schema.sql`, seeds default categories, educational articles, and money-saving tips from `database/seed_data.sql`, and creates a presentation demo account:

- **Demo Email:** `demo@smartfinance.local`
- **Demo Password:** `Demo@1234`

*(To initialize without the demo user, run `python database/init_db.py --no-demo`.)*

Alternatively, you can run the SQL scripts manually in MySQL Workbench or CLI:
```bash
mysql -u root -p < database/schema.sql
mysql -u root -p < database/seed_data.sql
```

---

## Running the Application

```bash
python app.py
```

Open your browser and visit:
```text
http://127.0.0.1:5000
```

---

## REST API Endpoints Overview

| Endpoint | Methods | Description |
| :--- | :--- | :--- |
| `/api/auth/register` | `POST` | Register a new user account |
| `/api/auth/login` | `POST` | Authenticate and start session |
| `/api/auth/logout` | `POST` | Clear session |
| `/api/auth/me` | `GET` | Get current logged-in user |
| `/api/dashboard` | `GET` | Dashboard KPIs, charts, alerts, goals, recent txns |
| `/api/categories` | `GET, POST` | List default/custom categories or add custom category |
| `/api/transactions` | `GET, POST` | List/filter transactions or add income/expense |
| `/api/transactions/<id>` | `PUT, DELETE` | Edit or delete user-owned transaction |
| `/api/budgets` | `GET, POST` | List monthly budgets + alerts or create/update budget |
| `/api/budgets/<id>` | `PUT, DELETE` | Update limit or remove budget |
| `/api/savings-goals` | `GET, POST` | List goals with auto calculations or create goal |
| `/api/savings-goals/<id>` | `PUT, DELETE` | Edit or delete savings goal |
| `/api/savings-goals/<id>/contribute` | `POST` | Add deposit toward a savings goal |
| `/api/literacy` | `GET` | Fetch educational articles & saving tips |
| `/api/reports/monthly` | `GET` | Monthly or date-filtered financial report JSON |
| `/api/reports/monthly/pdf` | `GET` | Export formatted PDF financial report |

---

## Testing Instructions

### Automated Test Suite (pytest)

Run unit tests (budget alerts, automatic savings math, validators) and API integration tests (authentication, user data isolation, CRUD, reports, PDF generation):

```bash
pytest -v
```

### Manual Verification Checklist (Presentation Walkthrough)

1. **Register & Login**: Create a new account or click **Fill Demo Credentials** on `/login`.
2. **Dashboard**: Inspect total income, expenses, savings, remaining budget, Chart.js doughnut & bar graphs, and active alert banners.
3. **Transactions**: Add an expense in `Food & Groceries` and verify immediate 80% / 100% budget alert feedback; test editing, filtering, and deleting.
4. **Monthly Budgets**: Change budget limits and verify progress bars turn green (`<80%`), amber (`80%-99%`), and red (`100%+`).
5. **Savings Goals**: Create a goal with a future deadline, observe automatic daily/weekly/monthly calculations, and click **+ Add Deposit**.
6. **Financial Literacy**: Search articles, open the reader modal, and filter tips by audience.
7. **Monthly Reports**: Select a month or custom date range and click **Export PDF Report** to download a complete PDF statement.

---

## Cloud Deployment (Vercel)

This project includes `vercel.json`, `api/index.py`, and `.vercelignore` for serverless deployment on **Vercel**. Because Vercel does not host MySQL, connect it to a free cloud MySQL provider such as **Aiven for MySQL** or **TiDB Cloud Serverless**.

1. **Provision Cloud MySQL**: Create a free MySQL database (e.g., on [Aiven](https://aiven.io)) and note `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME`.
2. **Initialize Tables Once From Your PC**:
   ```powershell
   $env:DB_HOST="<your-cloud-host>"
   $env:DB_PORT="<your-cloud-port>"
   $env:DB_USER="<your-cloud-user>"
   $env:DB_PASSWORD="<your-cloud-password>"
   $env:DB_NAME="<your-cloud-db>"
   $env:DB_SSL="True"
   $env:DB_SSL_VERIFY="False"
   .\.venv\Scripts\python.exe database\init_db.py
   ```
3. **Deploy on Vercel**: Import the GitHub repository at [vercel.com](https://vercel.com), add the production environment variables (`FLASK_ENV=production`, `FLASK_DEBUG=False`, `SESSION_COOKIE_SECURE=True`, `SECRET_KEY`, `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `DB_SSL=True`, `DB_SSL_VERIFY=False`), and click **Deploy**.
4. **Verify**: Visit your live URL (e.g. `https://smart-financial-planner.vercel.app`) and `/health` (`{"status": "ok"}`).

For full step-by-step instructions (including PythonAnywhere), see [`DEPLOYMENT.md`](DEPLOYMENT.md).
