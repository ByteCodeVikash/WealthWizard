# AI-Powered Personal Finance Tracker

A smart, AI-driven platform for modern personal finance management — combining voice input, receipt scanning, machine learning, and predictive analytics to help users take control of their financial future.

---

## Abstract

This platform uses **Tesseract OCR** for extracting transaction data from receipts, **FinBERT / Stanza NLP** for intelligent expense categorisation, and supports **voice-based transaction logging** via the **Web Speech API**. For smarter budgeting and forecasting it integrates **Linear Regression**, **Prophet**, and **LSTM models**. Key modules include **Group Expense Management** for shared finances, **Celery-based Reminders** to notify users about bills, and a **Razorpay** subscription system.

---

## Key Features

| Feature | Description |
|---|---|
| Receipt Scanning | Extract transaction data using Tesseract OCR |
| Voice Logging | Add expenses using voice input + Stanza NLP |
| Smart Categorisation | ML model (Naive Bayes + TF-IDF) classifies expenses |
| Forecasting | Linear Regression + Prophet for spending trends |
| AI Budgeting | Auto-adjusts budget limits based on actual spending |
| Group Expenses | Track and split shared spending with settlements |
| Bill Reminders | Celery scheduled reminders (daily at 9 AM) |
| Dashboard | Spending charts, forecasts, and savings goals |
| Premium Subscription | Razorpay monthly/yearly subscription |
| Admin Panel | User/transaction/payment/notification management |
| JWT Auth | Secure token-based REST API |

---

## Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | HTML5, Tailwind CSS v4, JavaScript, Web Speech API |
| Backend | Python 3.10+, Django 5.1, Django REST Framework |
| Database | SQLite (default) / PostgreSQL (production) |
| Authentication | JWT (SimpleJWT) + Django Sessions |
| Task Queue | Celery 5.4 + Redis (optional — falls back gracefully) |
| ML / AI | Scikit-learn, Stanza, PyTorch, Transformers (FinBERT) |
| Payments | Razorpay |
| OCR | Tesseract + pytesseract |

---

## Project Structure

```
Final-Year-Project/
├── backend/                  # Django project config (settings, urls, wsgi)
├── users/                    # Custom User model, Profile, FinancialData
├── transactions/             # Transaction/Budget models, voice NLP, ML categoriser
├── payments/                 # Payment, Subscription, RecurringPayment + Razorpay
├── group_expenses/           # Group, Member, Expense, Settlement
├── insights/                 # BudgetInsight, SavingsGoal, ML prediction
├── analytics/                # ActivityLog, admin statistics
├── notifications/            # Notification model (user + broadcast)
├── admin_dashboard/          # Admin panel views + HTML templates
├── frontend/                 # User-facing views + HTML templates
├── celery_app.py             # Celery app + beat schedule
├── categorizer_train.py      # Script to train the Naive Bayes ML model
├── transaction_classifier.pkl  # Pre-trained ML classifier
├── transaction_vectorizer.pkl  # Pre-trained TF-IDF vectorizer
├── transactions_dataset.csv  # Training data
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variable template
├── .env                      # Your local config (git-ignored)
└── manage.py
```

---

## Setup Instructions

### Prerequisites

| Tool | Version | Notes |
|---|---|---|
| Python | 3.10 – 3.12 | 3.12 recommended |
| pip | latest | `pip install --upgrade pip` |
| Git | any | for cloning |
| Tesseract OCR | 5.x | Optional (for receipt scanning) |
| Redis | 7.x | Optional (for background tasks) |
| PostgreSQL | 14+ | Optional (SQLite used by default) |

---

### 1 — Clone the repository

```bash
git clone https://github.com/ByteCodeVikash/Final-Year-Project.git
cd Final-Year-Project
```

---

### 2 — Create and activate a virtual environment

**Linux / macOS**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell)**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**Windows (Command Prompt)**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

---

### 3 — Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

> **Note — large packages:** `prophet`, `torch`, and `transformers` are heavy.
> For a quick local run you can skip them and install only the core packages:
> ```bash
> pip install Django djangorestframework djangorestframework_simplejwt \
>     django-cors-headers django-extensions django-celery-beat celery \
>     redis razorpay python-decouple Pillow scikit-learn pandas numpy \
>     stanza nltk joblib requests reportlab psycopg2-binary
> ```

---

### 4 — Configure environment variables

```bash
cp .env.example .env    # Linux / macOS
copy .env.example .env  # Windows
```

Open `.env` and update the values. The defaults work for SQLite without Redis:

```ini
SECRET_KEY=change-this-to-something-random
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Use SQLite (no database server needed)
DB_ENGINE=sqlite

# Leave blank to run Celery tasks synchronously (no Redis needed)
REDIS_URL=
```

#### Using PostgreSQL instead of SQLite

```ini
DB_ENGINE=postgresql
DB_NAME=finance_tracker
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

Then create the database:
```bash
# Linux / macOS
psql -U postgres -c "CREATE DATABASE finance_tracker;"

# Windows (in psql shell)
CREATE DATABASE finance_tracker;
```

---

### 5 — Run database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

---

### 6 — Create a superuser (admin access)

```bash
python manage.py createsuperuser
```

---

### 7 — Train the ML categorisation model (first time only)

The pre-trained `.pkl` files are already included. To retrain with fresh data:

```bash
python categorizer_train.py
```

---

### 8 — Download Stanza language model (first time only)

```bash
python -c "import stanza; stanza.download('en', processors='tokenize,ner')"
```

---

### 9 — Start the development server

```bash
python manage.py runserver
```

Open your browser at: **http://127.0.0.1:8000**

- Admin panel: http://127.0.0.1:8000/admin-panel/login/
- Django admin: http://127.0.0.1:8000/django-admin/
- REST API base: http://127.0.0.1:8000/api/

---

### 10 — (Optional) Start Redis and Celery

Only needed for background task scheduling (bill reminders etc.).

**Start Redis:**
```bash
# Linux / macOS
redis-server

# Windows — use WSL or the Redis Windows port:
# https://github.com/tporadowski/redis/releases
redis-server.exe
```

**Update `.env`:**
```ini
REDIS_URL=redis://localhost:6379/0
```

**Start Celery worker:**
```bash
# Linux / macOS
celery -A celery_app worker --loglevel=info

# Windows (use --pool=solo to avoid multiprocessing issues)
celery -A celery_app worker --loglevel=info --pool=solo
```

**Start Celery Beat (scheduled tasks):**
```bash
celery -A celery_app beat --loglevel=info
```

---

## API Endpoints (summary)

| Method | URL | Description |
|---|---|---|
| POST | `/api/token/` | Obtain JWT access + refresh tokens |
| POST | `/api/token/refresh/` | Refresh access token |
| POST | `/api/users/signup/` | Register new user |
| POST | `/api/users/login/` | Login (returns JWT) |
| GET/PUT | `/api/users/profile/` | Get / update profile |
| GET | `/api/transactions/` | List transactions (paginated) |
| POST | `/api/transactions/` | Create transaction |
| POST | `/api/transactions/process-voice-entry/` | Voice → transaction |
| GET | `/api/transactions/budget/` | List budgets |
| GET | `/api/transactions/upcoming-bills/` | Upcoming recurring payments |
| GET | `/api/transactions/export-csv/` | Export transactions as CSV |
| GET | `/api/insights/ai-insights/` | AI budget insights |
| GET | `/api/insights/savings-projections/` | Monthly savings forecast |
| GET | `/api/group-expenses/api/groups/` | List groups |
| GET | `/api/payments/recurring-payments/` | List recurring payments |
| GET | `/api/analytics/user-stats/` | Admin user statistics |

---

## Tesseract OCR Setup

Receipt scanning requires Tesseract to be installed on your system.

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

**Windows:**
Download the installer from: https://github.com/UB-Mannheim/tesseract/wiki
Add Tesseract to your PATH, e.g.:
```
C:\Program Files\Tesseract-OCR
```
Then in your code or `.env`:
```python
# If needed, set the path explicitly in your receipt-scanning view:
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

---

## Common Issues

| Problem | Solution |
|---|---|
| `ModuleNotFoundError: decouple` | `pip install python-decouple` |
| `stanza.download` hangs | Check internet connection; models are ~200 MB |
| `redis.exceptions.ConnectionError` | Leave `REDIS_URL=` blank in `.env` to use in-memory mode |
| `psycopg2` install fails on Windows | Use `psycopg2-binary` (already in requirements) |
| `PyAudio` install fails | Linux: `sudo apt-get install portaudio19-dev` first; Windows: install from wheel at https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio |
| `prophet` install fails | Try `pip install prophet` separately after installing `pystan` |
| Port 8000 already in use | `python manage.py runserver 8080` |

---

## Deployment Notes

Before deploying to production:

1. Set `DEBUG=False` in `.env`
2. Set a strong, unique `SECRET_KEY`
3. Set `ALLOWED_HOSTS=yourdomain.com`
4. Switch to PostgreSQL (`DB_ENGINE=postgresql`)
5. Set `CORS_ALLOW_ALL_ORIGINS=False` and configure `CORS_ALLOWED_ORIGINS`
6. Run `python manage.py collectstatic`
7. Use a production WSGI server (Gunicorn / uWSGI)

---

## License

This project is created for academic purposes as a Final Year Project.
# WealthWizard
