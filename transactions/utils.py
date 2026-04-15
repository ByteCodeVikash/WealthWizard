import os
import joblib
from django.db.models import Sum
from .models import alerts, Budget, Transaction

# ---------------------------------------------------------------------------
# ML model — loaded lazily to avoid crashing if .pkl files are missing
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'transaction_classifier.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, 'transaction_vectorizer.pkl')

_classifier = None
_vectorizer = None
_ml_loaded = False


def _load_ml_models():
    global _classifier, _vectorizer, _ml_loaded
    if _ml_loaded:
        return
    try:
        _classifier = joblib.load(MODEL_PATH)
        _vectorizer = joblib.load(VECTORIZER_PATH)
        _ml_loaded = True
    except Exception as e:
        print(f"[transactions.utils] Warning: ML models could not be loaded — {e}")
        _ml_loaded = True  # prevent repeated attempts


def categorize_transaction(description: str) -> str:
    """Predicts category for a given transaction description using the trained ML model."""
    _load_ml_models()
    if _classifier is None or _vectorizer is None:
        return 'Uncategorized'
    try:
        X_new = _vectorizer.transform([description])
        return _classifier.predict(X_new)[0]
    except Exception:
        return 'Uncategorized'


# ---------------------------------------------------------------------------
# Budget alert helper
# ---------------------------------------------------------------------------

def check_budget_alert(user):
    """Creates an alert if the user has spent >= 80% of a budget category."""
    for budget in Budget.objects.filter(user=user):
        spent = Transaction.objects.filter(
            user=user,
            category=budget.category,
            category_type='expense',
        ).aggregate(Sum('amount'))['amount__sum'] or 0

        if budget.monthly_limit > 0:
            usage_percentage = (spent / budget.monthly_limit) * 100
        else:
            usage_percentage = 0

        if usage_percentage >= 80:
            alerts.objects.create(
                user=user,
                message=(
                    f'You have used {usage_percentage:.2f}% of your budget for '
                    f'{budget.category}. Consider reviewing your spending.'
                ),
            )
