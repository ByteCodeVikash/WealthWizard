import numpy as np
import pandas as pd
from datetime import datetime, timedelta

from django.db.models import Sum
from sklearn.linear_model import LinearRegression

from transactions.models import Transaction, Budget
from insights.models import SavingsGoal


def get_spending_insights(user):
    """Generates spending insights per category."""
    transactions = Transaction.objects.filter(user=user).values('category', 'amount', 'date')

    if not transactions:
        return []

    df = pd.DataFrame(list(transactions))
    df['date'] = pd.to_datetime(df['date'])

    insights = df.groupby('category').agg(
        total_spent=pd.NamedAgg(column='amount', aggfunc='sum'),
        avg_spent=pd.NamedAgg(column='amount', aggfunc='mean'),
    ).reset_index()

    return insights.to_dict('records')


def predict_future_spending(user, category):
    """Predicts future spending using Linear Regression."""
    transactions = Transaction.objects.filter(user=user, category=category).values('amount', 'date')

    if len(transactions) < 3:
        return 'Insufficient data for forecasting'

    df = pd.DataFrame(list(transactions))
    df['date'] = pd.to_datetime(df['date'])
    df['days'] = (df['date'] - df['date'].min()).dt.days

    X = df[['days']].values
    y = df['amount'].values.astype(float)

    model = LinearRegression()
    model.fit(X, y)

    future_days = (datetime.today() - df['date'].min().to_pydatetime()).days + 30
    future_spending = model.predict(np.array([[future_days]]))[0]

    return round(float(future_spending), 2)


def suggest_savings(user):
    """Suggests cost-cutting tips based on spending behaviour."""
    insights = get_spending_insights(user)
    suggestions = []
    for item in insights:
        if float(item.get('total_spent', 0)) > 1000:
            suggestions.append(f"Reduce spending in {item['category']} to save more.")
    return suggestions


def track_savings_progress(user):
    """Auto-updates saved_amount in savings goals based on transactions."""
    goals = SavingsGoal.objects.filter(user=user, status='In Progress')

    for goal in goals:
        savings = (
            Transaction.objects.filter(
                user=user,
                category='Savings',
                date__lte=goal.deadline,
            ).aggregate(total_savings=Sum('amount'))['total_savings'] or 0.0
        )
        goal.saved_amount = savings
        goal.update_progress()
        goal.save()

    return goals
