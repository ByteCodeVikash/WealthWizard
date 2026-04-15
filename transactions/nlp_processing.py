"""
NLP-based voice transaction parser.

Uses the Stanza NLP pipeline to extract amount, transaction type, and
category from natural-language voice input such as:
  "I spent 500 rupees on food"
  "Received salary of 30000"
  "Paid 1200 for Netflix subscription"
"""
import logging

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Lazy pipeline loader — Stanza downloads language models on first use.
# The pipeline is loaded once and cached to avoid re-initialising on every call.
# ---------------------------------------------------------------------------

_nlp_pipeline = None
_pipeline_loaded = False


def _get_pipeline():
    global _nlp_pipeline, _pipeline_loaded
    if _pipeline_loaded:
        return _nlp_pipeline
    try:
        import stanza
        # Download the English model if not already present (silent after first run)
        stanza.download('en', processors='tokenize,ner', verbose=False)
        _nlp_pipeline = stanza.Pipeline('en', processors='tokenize,ner', verbose=False)
        logger.info('[NLP] Stanza pipeline loaded successfully.')
    except Exception as exc:
        logger.warning(f'[NLP] Stanza pipeline could not be loaded: {exc}')
        _nlp_pipeline = None
    finally:
        _pipeline_loaded = True
    return _nlp_pipeline


# ---------------------------------------------------------------------------
# Category keyword map
# ---------------------------------------------------------------------------

CATEGORY_MAP = {
    'salary': 'Salary',
    'deposit': 'Salary',
    'bonus': 'Salary',
    'income': 'Salary',
    'food': 'Food',
    'restaurant': 'Food',
    'dining': 'Food',
    'lunch': 'Food',
    'dinner': 'Food',
    'breakfast': 'Food',
    'rent': 'Rent',
    'shopping': 'Shopping',
    'groceries': 'Groceries',
    'supermarket': 'Groceries',
    'vegetables': 'Groceries',
    'subscription': 'Subscription',
    'netflix': 'Subscription',
    'spotify': 'Subscription',
    'amazon': 'Subscription',
    'electricity': 'Bills',
    'water': 'Bills',
    'internet': 'Bills',
    'wifi': 'Bills',
    'phone': 'Bills',
    'insurance': 'Insurance',
    'health': 'Insurance',
    'medical': 'Insurance',
    'fuel': 'Transport',
    'petrol': 'Transport',
    'car': 'Transport',
    'bus': 'Transport',
    'taxi': 'Transport',
    'uber': 'Transport',
    'auto': 'Transport',
    'metro': 'Transport',
    'loan': 'Loans',
    'emi': 'Loans',
    'mortgage': 'Loans',
    'gift': 'Gift',
    'donation': 'Donation',
    'charity': 'Donation',
    'entertainment': 'Entertainment',
    'movie': 'Entertainment',
    'concert': 'Entertainment',
    'travel': 'Travel',
    'flight': 'Travel',
    'hotel': 'Travel',
    'vacation': 'Travel',
    'education': 'Education',
    'tuition': 'Education',
    'course': 'Education',
    'savings': 'Savings',
}

INCOME_KEYWORDS = {'salary', 'deposit', 'bonus', 'income', 'received', 'credit'}


def _extract_amount_from_text(text: str) -> float | None:
    """Simple fallback: extract the first numeric value found in the text."""
    import re
    # Remove currency symbols and commas, then find numbers
    cleaned = text.replace('₹', '').replace(',', '')
    matches = re.findall(r'\b\d+(?:\.\d+)?\b', cleaned)
    if matches:
        try:
            return float(matches[0])
        except ValueError:
            pass
    return None


def process_voice_transaction(voice_text: str) -> dict:
    """
    Extracts transaction details from voice input.

    Returns a dict with:
        amount (float)
        transaction_type ('income' | 'expense')
        category (str)
    """
    text_lower = voice_text.lower().strip()
    amount = None
    category = 'Other'
    transaction_type = 'expense'

    # --- Try Stanza NER for amount ---
    nlp = _get_pipeline()
    if nlp is not None:
        try:
            doc = nlp(text_lower)
            for sentence in doc.sentences:
                for ent in sentence.ents:
                    if ent.type == 'MONEY':
                        raw = ent.text.replace('₹', '').replace(',', '').strip()
                        try:
                            amount = float(raw.split()[0])  # take first token (the number)
                        except (ValueError, IndexError):
                            pass
        except Exception as exc:
            logger.warning(f'[NLP] Stanza processing error: {exc}')

    # --- Fallback: regex amount extraction ---
    if amount is None:
        amount = _extract_amount_from_text(text_lower)

    # --- Category & type detection ---
    words = text_lower.replace(',', ' ').split()
    for word in words:
        if word in CATEGORY_MAP:
            category = CATEGORY_MAP[word]
            break

    # Determine transaction type
    if any(w in words for w in INCOME_KEYWORDS):
        transaction_type = 'income'
    if category == 'Salary':
        transaction_type = 'income'

    return {
        'amount': amount if amount is not None else 0.0,
        'transaction_type': transaction_type,
        'category': category,
    }
