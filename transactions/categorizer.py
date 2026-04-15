import os
import joblib
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'transaction_classifier.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, 'transaction_vectorizer.pkl')

_classifier = None
_vectorizer = None
_loaded = False


def _load_models():
    global _classifier, _vectorizer, _loaded
    if _loaded:
        return
    try:
        _classifier = joblib.load(MODEL_PATH)
        _vectorizer = joblib.load(VECTORIZER_PATH)
    except Exception as e:
        print(f'[categorizer] Warning: could not load ML models — {e}')
    _loaded = True


def categorize_transaction(description: str) -> str:
    """Categorizes a transaction description using the trained ML model."""
    _load_models()
    if _classifier is None or _vectorizer is None:
        return 'Uncategorized'
    try:
        X_new = _vectorizer.transform([description])
        return _classifier.predict(X_new)[0]
    except Exception:
        return 'Uncategorized'


def update_category(description: str, correct_category: str) -> str:
    """Incrementally retrains the model with a corrected label."""
    _load_models()
    if _classifier is None or _vectorizer is None:
        return 'ML models not available — cannot update category.'
    try:
        df = pd.DataFrame([[description, correct_category]], columns=['description', 'category'])
        X_train = _vectorizer.transform(df['description'])
        _classifier.partial_fit(X_train, df['category'], classes=_classifier.classes_)
        joblib.dump(_classifier, MODEL_PATH)
        return f'Model updated with new category: {correct_category}'
    except Exception as e:
        return f'Failed to update model: {e}'
