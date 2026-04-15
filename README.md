# AI-Powered Personal Finance Tracker

A smart web application that helps you manage your money using Artificial Intelligence.
Track your income and expenses, get budget suggestions, split bills with friends, scan receipts, log transactions using your voice, and receive bill reminders — all in one place.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Tech Stack](#2-tech-stack)
3. [Prerequisites](#3-prerequisites)
4. [Installation Guide — Windows](#4-installation-guide--windows)
5. [Installation Guide — Linux (Ubuntu / Kali)](#5-installation-guide--linux-ubuntukali)
6. [Environment Variables (.env)](#6-environment-variables-env)
7. [Running the Project](#7-running-the-project)
8. [Common Errors and Fixes](#8-common-errors-and-fixes)
9. [Optional Setup — PostgreSQL](#9-optional-setup--postgresql)
10. [Optional Setup — Redis & Celery](#10-optional-setup--redis--celery)
11. [Project Notes](#11-project-notes)

---

## 1. Project Overview

**AI-Powered Personal Finance Tracker** is a full-stack web application built as a Final Year Project. It helps users manage their personal finances intelligently.

### What It Does

| Feature | Description |
|---|---|
| Transaction Tracking | Add, view, filter, and export your income and expenses |
| Voice Logging | Say "I spent 500 on food" and the app saves it automatically |
| Receipt Scanning | Upload a photo of a receipt and the app reads the amount |
| Smart Categorisation | AI automatically puts your transactions in the right category |
| Budget Management | Set monthly spending limits; AI suggests adjustments |
| Spending Forecasts | Predicts your future spending based on past behaviour |
| Savings Goals | Set a savings target with a deadline and track your progress |
| Group Expenses | Split bills equally with friends and track who owes what |
| Bill Reminders | Get reminded before recurring bills are due |
| Premium Subscription | Razorpay-powered monthly/yearly subscription plan |
| Admin Panel | Manage users, transactions, payments, and send notifications |

---

## 2. Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Django 5.1, Django REST Framework |
| Frontend | HTML5, Tailwind CSS, JavaScript |
| Database | SQLite (default) or PostgreSQL (optional) |
| Authentication | JWT Tokens (SimpleJWT) + Django Sessions |
| Task Queue | Celery + Redis (optional — works without it) |
| AI / ML | Scikit-learn, Stanza NLP, PyTorch, Transformers (FinBERT) |
| Payments | Razorpay |
| OCR | Tesseract (for receipt scanning) |
| Voice Input | Web Speech API + Stanza |

---

## 3. Prerequisites

Before you start, make sure you have the following installed:

### Required

| Tool | Recommended Version | Why It's Needed |
|---|---|---|
| Python | **3.10 or 3.11** | Runs the Django backend |
| pip | Latest | Installs Python packages |
| Git | Any | To download the project |

### Optional (Project Works Without These)

| Tool | Why It's Needed |
|---|---|
| PostgreSQL 14+ | Production-grade database (SQLite is used by default) |
| Redis 7+ | Background tasks and bill reminder scheduling |
| Tesseract OCR 5+ | Receipt scanning feature |

> **Tip for beginners:** Start with just Python and pip. You do NOT need PostgreSQL, Redis, or Tesseract to run the project for the first time.

---

## 4. Installation Guide — Windows

Follow every step carefully. Commands are written so you can copy and paste them directly.

---

### Step 1 — Install Python

1. Open your browser and go to: **https://www.python.org/downloads/**
2. Click the yellow **"Download Python 3.11.x"** button
3. Run the downloaded installer (e.g., `python-3.11.9-amd64.exe`)
4. **IMPORTANT:** On the first screen of the installer, tick the checkbox that says **"Add Python to PATH"** before clicking Install Now

   ![Add to PATH checkbox](https://docs.python.org/3/_images/win_installer.png)

5. Click **"Install Now"** and wait for it to finish
6. Click **"Close"**

**Verify the installation** — open Command Prompt and type:

```cmd
python --version
```

You should see something like:

```
Python 3.11.9
```

If you see an error, restart your computer and try again.

---

### Step 2 — Install Git

1. Go to **https://git-scm.com/download/win**
2. Download the installer and run it
3. Click **Next** on every screen (default options are fine)
4. Click **Finish**

**Verify:**
```cmd
git --version
```

---

### Step 3 — Open Command Prompt

Press `Windows + R`, type `cmd`, and press **Enter**.

Or search for **"Command Prompt"** in the Start Menu and open it.

> **Tip:** You can also use **PowerShell** — all commands in this guide work in both.

---

### Step 4 — Download the Project

```cmd
git clone https://github.com/ByteCodeVikash/Final-Year-Project.git
```

Then move into the project folder:

```cmd
cd Final-Year-Project
```

---

### Step 5 — Create a Virtual Environment

A virtual environment keeps the project's packages separate from the rest of your computer. Think of it as a clean, isolated workspace just for this project.

```cmd
python -m venv venv
```

This creates a folder called `venv` inside the project.

---

### Step 6 — Activate the Virtual Environment

```cmd
venv\Scripts\activate
```

After running this, you will see `(venv)` at the start of your command prompt line, like this:

```
(venv) C:\Users\YourName\Final-Year-Project>
```

> **PowerShell users — if you get a "running scripts is disabled" error:**
> Run this command once to fix it:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```
> Then run `venv\Scripts\Activate.ps1` again.

> **Remember:** Every time you open a new Command Prompt window, you must activate the virtual environment again before running any Django commands.

---

### Step 7 — Upgrade pip

```cmd
python -m pip install --upgrade pip
```

---

### Step 8 — Install Project Dependencies

```cmd
pip install -r requirements.txt
```

This will take a few minutes as it downloads all the required packages. You will see a lot of text scrolling — this is normal.

> **Slow internet or install errors?** Use this shorter command to install only the essential packages needed to run the project:
> ```cmd
> pip install Django djangorestframework djangorestframework_simplejwt django-cors-headers django-extensions django-celery-beat django-filter celery redis razorpay python-decouple Pillow scikit-learn pandas numpy stanza nltk joblib requests reportlab psycopg2-binary
> ```

---

### Step 9 — Create the .env File

The `.env` file stores your project's secret settings. We have provided a ready-made template called `.env.example`.

Copy it to create your own `.env`:

```cmd
copy .env.example .env
```

You do NOT need to change anything for the basic local setup — the default settings work as-is.

> **Want to see what's inside?** Open it with Notepad:
> ```cmd
> notepad .env
> ```

---

### Step 10 — Run Database Migrations

This creates all the necessary database tables:

```cmd
python manage.py makemigrations
python manage.py migrate
```

You will see a list of items being applied, each ending with `OK`. If you see any errors here, check the [Common Errors](#8-common-errors-and-fixes) section.

---

### Step 11 — Create an Admin Account

Run this single command to create your login account:

```cmd
python manage.py shell -c "from users.models import User; User.objects.create_superuser(username='admin', email='admin@admin.com', password='admin123', phone_no='9999999999') if not User.objects.filter(email='admin@admin.com').exists() else print('Admin already exists')"
```

This creates:
- **Email:** `admin@admin.com`
- **Password:** `admin123`

> To set your own email and password instead, run:
> ```cmd
> python manage.py createsuperuser
> ```
> It will ask you to type an email and password interactively.

---

### Step 12 — Run the Server

```cmd
python manage.py runserver
```

You should see this output:

```
Watching for file changes with StatReloader
Performing system checks...

System check identified no issues (0 silenced).
Django version 5.1.6, using settings 'backend.settings'
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

Open your browser and go to **http://127.0.0.1:8000/**

The page will automatically redirect you to the login page. Log in with `admin@admin.com` and `admin123`.

To stop the server, press `Ctrl + C` in the Command Prompt.

---

## 5. Installation Guide — Linux (Ubuntu/Kali)

---

### Step 1 — Install Python and Git

```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip git -y
```

Verify:

```bash
python3.11 --version
git --version
```

---

### Step 2 — Download the Project

```bash
git clone https://github.com/ByteCodeVikash/Final-Year-Project.git
cd Final-Year-Project
```

---

### Step 3 — Create and Activate Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate
```

You should see `(venv)` at the start of your terminal prompt.

> Every time you open a new terminal, run `source venv/bin/activate` before any Django commands.

---

### Step 4 — Upgrade pip

```bash
pip install --upgrade pip
```

---

### Step 5 — Install Dependencies

```bash
pip install -r requirements.txt
```

> For a quick install (core packages only):
> ```bash
> pip install Django djangorestframework djangorestframework_simplejwt django-cors-headers django-extensions django-celery-beat django-filter celery redis razorpay python-decouple Pillow scikit-learn pandas numpy stanza nltk joblib requests reportlab psycopg2-binary
> ```

---

### Step 6 — Create .env File

```bash
cp .env.example .env
```

No changes needed for the default SQLite setup.

---

### Step 7 — Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

---

### Step 8 — Create Admin Account

```bash
python manage.py shell -c "
from users.models import User
if not User.objects.filter(email='admin@admin.com').exists():
    User.objects.create_superuser(username='admin', email='admin@admin.com', password='admin123', phone_no='9999999999')
    print('Admin created: admin@admin.com / admin123')
else:
    print('Admin already exists')
"
```

---

### Step 9 — Run the Server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

---

## 6. Environment Variables (.env)

The `.env` file contains your project's configuration. **Never share this file or commit it to Git.**

Here is what each variable means:

```ini
# A long random string used to secure your app.
# Change this before putting the app on a live server.
SECRET_KEY=django-insecure-dev-key-please-change-before-deploying-abc123

# Set to False when deploying to a live server
DEBUG=True

# Comma-separated list of allowed hostnames (no spaces)
ALLOWED_HOSTS=localhost,127.0.0.1

# -------------------------------------------------------
# DATABASE
# Use "sqlite" for local development — no setup needed.
# Use "postgresql" for a real database server.
# -------------------------------------------------------
DB_ENGINE=sqlite

# These are only used when DB_ENGINE=postgresql
DB_NAME=finance_tracker
DB_USER=postgres
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432

# -------------------------------------------------------
# REDIS / CELERY
# Leave empty to run without Redis (tasks run immediately).
# Set to redis://localhost:6379/0 when Redis is running.
# -------------------------------------------------------
REDIS_URL=

# -------------------------------------------------------
# RAZORPAY PAYMENTS
# Use test keys during development (they start with rzp_test_)
# -------------------------------------------------------
RAZORPAY_KEY_ID=rzp_test_RcJak5fcO3zfR9
RAZORPAY_KEY_SECRET=ul8MqhYAbfpeikySEmq7vr6B

# Email address shown as sender
DEFAULT_FROM_EMAIL=financetracker@gmail.com

# Allow all websites to call the REST API
CORS_ALLOW_ALL_ORIGINS=True
```

> **Beginner tip:** The default values work for local development. You only need to change things when setting up PostgreSQL, real Razorpay keys, or deploying to a server.

---

## 7. Running the Project

After the one-time setup is done, use these commands every time you want to start the project:

### Windows

```cmd
cd Final-Year-Project
venv\Scripts\activate
python manage.py runserver
```

### Linux

```bash
cd Final-Year-Project
source venv/bin/activate
python manage.py runserver
```

---

### Pages You Can Visit

Once the server is running, open these URLs in your browser:

| Page | URL | Notes |
|---|---|---|
| Home | http://127.0.0.1:8000/ | Redirects to login automatically |
| Admin Login | http://127.0.0.1:8000/admin-panel/login/ | Main application login page |
| Django Admin | http://127.0.0.1:8000/django-admin/ | Database management panel |
| REST API Root | http://127.0.0.1:8000/api/ | Use with Postman or frontend |

### Default Login Credentials

| Field | Value |
|---|---|
| Email | `admin@admin.com` |
| Password | `admin123` |

---

## 8. Common Errors and Fixes

---

### `ModuleNotFoundError: No module named 'decouple'`

**Cause:** The `python-decouple` package is missing.

```bash
pip install python-decouple
```

---

### `ModuleNotFoundError: No module named 'django'` (or any other module)

**Cause:** The virtual environment is not activated.

**Windows:**
```cmd
venv\Scripts\activate
```

**Linux:**
```bash
source venv/bin/activate
```

Check that you see `(venv)` in your terminal, then try again.

---

### Stanza download is very slow or fails

**Cause:** Stanza downloads a ~200 MB language model on first use.

**Fix:** Run this manually with a stable internet connection:

```bash
python -c "import stanza; stanza.download('en', processors='tokenize,ner')"
```

If it still fails, don't worry — the voice input feature will fall back to simple keyword matching automatically. The rest of the app works fine.

---

### `redis.exceptions.ConnectionError` or `Connection refused on port 6379`

**Cause:** Redis is not installed or not running.

**Fix:** Open your `.env` file and make sure the Redis line is blank:

```ini
REDIS_URL=
```

When this is empty, the app runs background tasks without Redis. All features still work.

---

### `Error: That port is already in use` or `Address already in use`

**Cause:** Port 8000 is occupied by another process.

**Fix — Run on a different port:**
```bash
python manage.py runserver 8080
```

Then visit **http://127.0.0.1:8080/**

**Fix — Free up port 8000:**

Windows:
```cmd
netstat -ano | findstr :8000
```
Look for the PID number in the last column, then:
```cmd
taskkill /PID 12345 /F
```
(Replace `12345` with the actual PID)

Linux:
```bash
fuser -k 8000/tcp
```

---

### `django.db.utils.OperationalError: no such table`

**Cause:** Migrations have not been run.

```bash
python manage.py makemigrations
python manage.py migrate
```

---

### `FATAL: password authentication failed for user "postgres"`

**Cause:** `DB_ENGINE=postgresql` is set in `.env` but PostgreSQL is not configured.

**Fix:** Switch back to SQLite — open `.env` and set:

```ini
DB_ENGINE=sqlite
```

---

### `PyAudio` fails to install on Windows

**Cause:** PyAudio requires a C compiler on Windows.

**Fix:** Download a pre-built wheel from:
**https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio**

For Python 3.11 on 64-bit Windows, download `PyAudio-0.2.14-cp311-cp311-win_amd64.whl`, then:

```cmd
pip install PyAudio-0.2.14-cp311-cp311-win_amd64.whl
```

---

### `prophet` or `pystan` fails to install

**Fix:** Try installing prophet separately:
```bash
pip install prophet
```

If it still fails, you can skip it — the app uses Linear Regression as a fallback for spending forecasts.

---

### `python manage.py createsuperuser` says "not running in a TTY"

**Cause:** This happens in some terminals that do not support interactive input.

**Fix:** Use the shell command instead:
```bash
python manage.py shell -c "from users.models import User; User.objects.create_superuser(username='admin', email='admin@admin.com', password='admin123', phone_no='9999999999') if not User.objects.filter(email='admin@admin.com').exists() else None"
```

---

## 9. Optional Setup — PostgreSQL

By default the project uses **SQLite**, which is a simple file stored in the project folder (`db.sqlite3`). You only need PostgreSQL for production use.

### Install PostgreSQL

**Windows:**
1. Download the installer from **https://www.postgresql.org/download/windows/**
2. Run it and follow the steps (remember the password you set for the `postgres` user)
3. PostgreSQL will be installed as a Windows service and start automatically

**Linux:**
```bash
sudo apt install postgresql postgresql-contrib -y
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### Create the Database

**Windows** — Open **pgAdmin** (installed with PostgreSQL), connect, and run:
```sql
CREATE DATABASE finance_tracker;
```

**Linux:**
```bash
sudo -u postgres psql -c "CREATE DATABASE finance_tracker;"
```

### Update .env

```ini
DB_ENGINE=postgresql
DB_NAME=finance_tracker
DB_USER=postgres
DB_PASSWORD=your_password_here
DB_HOST=localhost
DB_PORT=5432
```

### Run Migrations

```bash
python manage.py migrate
```

---

## 10. Optional Setup — Redis & Celery

Redis enables background task processing, which is used for bill reminder notifications. Without Redis, reminders still work — they just run immediately instead of being scheduled.

### Install Redis

**Windows:**
1. Download the Windows port from: **https://github.com/tporadowski/redis/releases**
2. Download `Redis-x64-x.x.xxx.msi` and run the installer
3. Redis will start automatically as a Windows service

Verify:
```cmd
redis-cli ping
```
Expected output: `PONG`

**Linux:**
```bash
sudo apt install redis-server -y
sudo systemctl start redis
redis-cli ping
```

### Update .env

```ini
REDIS_URL=redis://localhost:6379/0
```

### Start Celery Worker

Open a **new terminal window** (keep the Django server running in the first), activate the virtual environment, then:

**Windows:**
```cmd
venv\Scripts\activate
celery -A celery_app worker --loglevel=info --pool=solo
```

> The `--pool=solo` flag is **required on Windows** to avoid multiprocessing errors.

**Linux:**
```bash
source venv/bin/activate
celery -A celery_app worker --loglevel=info
```

### Start Celery Beat (for scheduled reminders)

Open a **third terminal window**:

**Windows:**
```cmd
venv\Scripts\activate
celery -A celery_app beat --loglevel=info
```

**Linux:**
```bash
source venv/bin/activate
celery -A celery_app beat --loglevel=info
```

---

## 11. Project Notes

| Topic | Details |
|---|---|
| Default database | SQLite — a file called `db.sqlite3` in the project folder |
| Redis / Celery | Optional — tasks run synchronously without Redis |
| Stanza NLP | Downloads ~200 MB language model on first voice input use |
| ML models | Pre-trained `.pkl` files are included — no training needed to start |
| Tailwind CSS | Loaded via CDN — no `npm install` required |
| `.env` file | Git-ignored — never commit it; use `.env.example` as the template |

### Project Folder Structure

```
Final-Year-Project/
├── backend/            → Django settings, main URL config
├── users/              → User accounts, profiles, financial data
├── transactions/       → Transactions, budgets, voice NLP, ML
├── payments/           → Razorpay, subscriptions, recurring bills
├── group_expenses/     → Split bills, group management, settlements
├── insights/           → AI budget suggestions, savings goals
├── analytics/          → Admin statistics, activity logs
├── notifications/      → User and broadcast notifications
├── admin_dashboard/    → Admin panel (HTML + views)
├── frontend/           → User-facing pages (HTML + views)
├── celery_app.py       → Background task scheduler setup
├── categorizer_train.py→ Script to retrain the ML model
├── manage.py           → Django command runner
├── requirements.txt    → All Python dependencies
├── .env                → Your local secrets (DO NOT commit)
└── .env.example        → Template — copy this to create .env
```

---

## Quick Start Cheatsheet

```bash
# 1. Clone the project
git clone https://github.com/ByteCodeVikash/Final-Year-Project.git
cd Final-Year-Project

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate      # Linux / macOS
venv\Scripts\activate         # Windows

# 3. Install packages
pip install -r requirements.txt

# 4. Set up config file
cp .env.example .env          # Linux
copy .env.example .env        # Windows

# 5. Create database tables
python manage.py makemigrations
python manage.py migrate

# 6. Create admin login
python manage.py shell -c "from users.models import User; User.objects.create_superuser(username='admin', email='admin@admin.com', password='admin123', phone_no='9999999999') if not User.objects.filter(email='admin@admin.com').exists() else None"

# 7. Start the server
python manage.py runserver
```

Open **http://127.0.0.1:8000** — log in with `admin@admin.com` / `admin123`

---

*AI-Powered Personal Finance Tracker — Final Year Project*
