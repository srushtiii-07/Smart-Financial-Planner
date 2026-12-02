# Cloud Deployment Guide — Smart Financial Planner

You can deploy this Flask + MySQL application for **free** on **Vercel** (recommended if you want a `*.vercel.app` URL) or **PythonAnywhere** (all-in-one Flask + MySQL).

---

## Option A: Deploy on Vercel (`https://smart-financial-planner.vercel.app`)

> **Important Note on MySQL:** Vercel hosts your Flask app as serverless functions and does **not** host a MySQL database. Your local `localhost` MySQL cannot be reached from Vercel. You need a free cloud MySQL database (such as **Aiven for MySQL** or **TiDB Cloud Serverless**) first.

### Step 1: Create a Free Cloud MySQL Database (Aiven)

1. Go to [https://aiven.io](https://aiven.io) and sign up for a free account (no credit card required for the free tier).
2. Click **Create Service** -> Select **MySQL** -> Choose the **Free** plan and a region near you -> Click **Create Service**.
3. Wait 1–2 minutes until the service status becomes **Running**.
4. From the Aiven **Overview** tab, copy:
   - **Host** (e.g. `mysql-xxxx.aivencloud.com`)
   - **Port** (e.g. `12345`)
   - **User** (`avnadmin`)
   - **Password** (keep secret)
   - **Database name** (`defaultdb`)

*(Alternative: **TiDB Cloud Serverless** at [https://tidbcloud.com](https://tidbcloud.com) — also free and MySQL-compatible.)*

---

### Step 2: Initialize the Cloud Database Tables (Run Once From Your PC)

Temporarily set your cloud MySQL values in your local shell (do not commit them) and run `database/init_db.py`:

```powershell
$env:DB_HOST="<your-aiven-host>"
$env:DB_PORT="<your-aiven-port>"
$env:DB_USER="avnadmin"
$env:DB_PASSWORD="<your-aiven-password>"
$env:DB_NAME="defaultdb"
$env:DB_SSL="True"
$env:DB_SSL_VERIFY="False"

.\.venv\Scripts\python.exe database\init_db.py
```

Expected output:
- Creates all 7 tables (`users`, `categories`, `transactions`, `budgets`, `savings_goals`, `literacy_articles`, `saving_tips`)
- Seeds default categories, literacy articles, saving tips, and the demo account (`demo@smartfinance.local` / `Demo@1234`)

*(Clear the shell or close PowerShell afterwards so the temporary variables are gone; your local `.env` remains untouched.)*

---

### Step 3: Push Your Latest Code to GitHub

From your local `smart-financial-planner` folder:

```powershell
git add .
git commit -m "Prepare project for Vercel deployment"
git push origin main
```

> Make sure `.env` is **never** committed (`.gitignore` and `.vercelignore` already exclude it).

---

### Step 4: Import & Deploy on Vercel

1. Go to [https://vercel.com](https://vercel.com) and sign in with **GitHub**.
2. Click **Add New...** -> **Project**.
3. Import your repository **`srushtiii-07/Smart-Financial-Planner`**.
4. Set **Project Name** to `smart-financial-planner` (if available, your URL will be `https://smart-financial-planner.vercel.app`; otherwise Vercel assigns a unique `*.vercel.app` URL).
5. Leave **Framework Preset** as **Other** (Vercel automatically uses `vercel.json` and `api/index.py`).
6. Open **Environment Variables** and add:

   | Key | Value |
   |-----|-------|
   | `FLASK_ENV` | `production` |
   | `FLASK_DEBUG` | `False` |
   | `SESSION_COOKIE_SECURE` | `True` |
   | `SECRET_KEY` | *(generate with `python -c "import secrets; print(secrets.token_hex(32))"`) * |
   | `DB_HOST` | `<your-aiven-host>` |
   | `DB_PORT` | `<your-aiven-port>` |
   | `DB_USER` | `avnadmin` |
   | `DB_PASSWORD` | `<your-aiven-password>` |
   | `DB_NAME` | `defaultdb` |
   | `DB_SSL` | `True` |
   | `DB_SSL_VERIFY` | `False` |

7. Click **Deploy**.

---

### Step 5: Verify Your Live Public Website

Once Vercel finishes building (~1 minute), open your public URL:
- `https://smart-financial-planner.vercel.app` (or the URL shown in Vercel)
- Health check: `https://smart-financial-planner.vercel.app/health` -> `{"status": "ok"}`

Sign in with `demo@smartfinance.local` / `Demo@1234` or register a new user!

---

## Option B: Deploy on PythonAnywhere (Free All-in-One Flask + MySQL)

If you prefer hosting Flask and MySQL together in one free account:

1. Create a free Beginner account at [https://www.pythonanywhere.com](https://www.pythonanywhere.com).
2. In a **Bash** console:
   ```bash
   git clone https://github.com/srushtiii-07/Smart-Financial-Planner.git
   cd Smart-Financial-Planner
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. In the **Databases** tab, set a MySQL password and create `finance_db` (becomes `<username>$finance_db` on `<username>.mysql.pythonanywhere-services.com`).
4. Create `.env` inside `~/Smart-Financial-Planner` with `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME=<username>$finance_db`, `SECRET_KEY`, `FLASK_ENV=production`, `FLASK_DEBUG=False`, `SESSION_COOKIE_SECURE=True`, then run `python database/init_db.py`.
5. In the **Web** tab, choose **Manual configuration**, set **Source code**, **Working directory**, and **Virtualenv** (`/home/<username>/Smart-Financial-Planner/.venv`), update the WSGI file to load `.env` and `from wsgi import application`, map `/static/`, and click **Reload**.
