import json
from datetime import datetime, timedelta

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils.timezone import now
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Sum

from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import BudgetInsight, SavingsGoal
from .serializers import BudgetInsightSerializer
from .utils import get_spending_insights, predict_future_spending, suggest_savings, track_savings_progress
from transactions.models import Transaction, Budget, BudgetHistory
from notifications.models import Notification


# ---------------------------------------------------------------------------
# Spending insights
# ---------------------------------------------------------------------------

@login_required
def spending_insights_view(request):
    insights = get_spending_insights(request.user)
    return JsonResponse({'spending_insights': insights}, safe=False)


@login_required
def forecast_spending_view(request, category):
    forecast = predict_future_spending(request.user, category)
    return JsonResponse({'forecasted_spending': forecast})


@login_required
def savings_suggestions_view(request):
    suggestions = suggest_savings(request.user)
    return JsonResponse({'savings_recommendations': suggestions})


# ---------------------------------------------------------------------------
# Savings goals
# ---------------------------------------------------------------------------

@csrf_exempt
@login_required
def add_savings_goal(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        goal = SavingsGoal.objects.create(
            user=request.user,
            goal_name=data['goal_name'],
            target_amount=data['target_amount'],
            deadline=datetime.strptime(data['deadline'], '%Y-%m-%d').date(),
        )
        return JsonResponse({'message': 'Goal created successfully!', 'goal_id': goal.id})
    return JsonResponse({'error': 'POST request required'}, status=405)


@login_required
def get_savings_progress(request):
    track_savings_progress(request.user)
    goals = SavingsGoal.objects.filter(user=request.user).values()
    return JsonResponse({'goals': list(goals)}, safe=False)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_goal_savings(request):
    user = request.user
    goal_id = request.data.get('goal_id')
    saved_amount = request.data.get('saved_amount')

    try:
        goal = SavingsGoal.objects.get(id=goal_id, user=user)
        goal.saved_amount = saved_amount
        goal.save()

        if goal.saved_amount >= goal.target_amount:
            Notification.objects.create(
                user=user,
                message=f'Congratulations! You have completed your savings goal: {goal.goal_name}',
                is_read=False,
            )

        return Response({'message': 'Goal updated successfully.'})
    except SavingsGoal.DoesNotExist:
        return Response({'error': 'Goal not found.'}, status=404)


# ---------------------------------------------------------------------------
# AI insights
# ---------------------------------------------------------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ai_insights(request):
    """Generates AI insights based on budget history and spending patterns."""
    user = request.user
    last_30_days = now() - timedelta(days=30)
    insights = []

    budget_history = BudgetHistory.objects.filter(user=user).values(
        'category', 'previous_limit', 'actual_spent', 'suggested_limit'
    )

    for record in budget_history:
        category = record['category']
        prev_limit = record['previous_limit']
        spent = record['actual_spent']
        suggested = record['suggested_limit']

        if spent > prev_limit:
            insights.append({
                'title': f'Overspending in {category}',
                'message': f'You spent ₹{spent}, exceeding your ₹{prev_limit} budget.',
                'suggested_budget': float(suggested),
                'category': category,
                'action_url': '#',
            })
        else:
            insights.append({
                'title': f'Good Budget Control in {category}',
                'message': f'You stayed within your ₹{prev_limit} budget. Suggested new budget: ₹{suggested}',
                'suggested_budget': float(suggested),
                'category': category,
                'action_url': '#',
            })

    return Response(insights)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def accept_suggested_budget(request):
    """Updates the user's budget with the AI-suggested limit."""
    category = request.data.get('category')
    new_limit = request.data.get('new_limit')

    if not category or not new_limit:
        return Response({'error': 'Missing category or new limit'}, status=400)

    budget, _ = Budget.objects.get_or_create(user=request.user, category=category)
    budget.monthly_limit = new_limit
    budget.save()

    return Response({'message': f'Budget updated successfully for {category}!', 'new_limit': new_limit})


class BudgetInsightView(generics.ListAPIView):
    serializer_class = BudgetInsightSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return BudgetInsight.objects.filter(user=self.request.user)


# ---------------------------------------------------------------------------
# Savings analytics
# ---------------------------------------------------------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_savings_insights(request):
    """Fetch AI-based savings recommendations for the user."""
    insights = BudgetInsight.objects.filter(user=request.user).order_by('-created_at')
    insights_list = [
        {
            'category': i.category,
            'average_spending': float(i.average_spending),
            'forecasted_spending': float(i.forecasted_spending),
            'savings_recommendation': i.savings_recommendation,
        }
        for i in insights
    ]
    return Response(insights_list, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_savings_projections(request):
    """Fetch monthly savings projections based on past spending trends."""
    user = request.user
    current_year = now().year
    current_month = now().month

    budget_history = (
        BudgetHistory.objects
        .filter(user=user, year=current_year)
        .values('month')
        .annotate(total_saved=Sum('suggested_limit'))
        .order_by('month')
    )

    future_budget = (
        Budget.objects
        .filter(user=user)
        .aggregate(total_budget=Sum('monthly_limit'))
    )['total_budget'] or 0

    months = []
    savings_data = []

    for entry in budget_history:
        month_name = datetime(current_year, entry['month'], 1).strftime('%b')
        months.append(month_name)
        savings_data.append(float(entry['total_saved']))

    for i in range(1, 4):
        future_month = (current_month + i - 1) % 12 + 1
        future_month_name = datetime(current_year, future_month, 1).strftime('%b')
        months.append(future_month_name)
        prev = savings_data[-1] if savings_data else 0
        savings_data.append(prev + float(future_budget))

    return Response({'months': months, 'amounts': savings_data}, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_monthly_savings_history(request):
    """Fetch monthly savings history for the user."""
    savings_history = (
        BudgetHistory.objects
        .filter(user=request.user)
        .values('month', 'year')
        .annotate(
            total_saved=Sum('suggested_limit'),
            actual_spent=Sum('actual_spent'),
            previous_limit=Sum('previous_limit'),
        )
        .order_by('year', 'month')
    )

    history_list = [
        {
            'month': datetime(year=e['year'], month=e['month'], day=1).strftime('%b %Y'),
            'total_saved': float(e['total_saved'] or 0),
            'actual_spent': float(e['actual_spent'] or 0),
            'previous_limit': float(e['previous_limit'] or 0),
        }
        for e in savings_history
    ]
    return Response(history_list)


# ---------------------------------------------------------------------------
# Notification helpers (used by insights module)
# ---------------------------------------------------------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_notifications(request):
    """Fetch unread notifications for the user (direct + broadcast)."""
    from django.db.models import Q
    user = request.user
    subscription_type = 'premium' if user.is_premium else 'free'

    notifications = Notification.objects.filter(
        Q(user=user) | Q(recipients__in=['all', subscription_type]),
        is_read=False,
    ).order_by('-timestamp')

    notifications_list = [
        {
            'id': n.id,
            'title': n.title,
            'message': n.message,
            'created_at': n.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
        }
        for n in notifications
    ]
    return Response(notifications_list)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_notifications_read(request):
    """Mark all notifications for this user as read."""
    from django.db.models import Q
    user = request.user
    subscription_type = 'premium' if user.is_premium else 'free'

    Notification.objects.filter(
        Q(user=user) | Q(recipients__in=['all', subscription_type]),
        is_read=False,
    ).update(is_read=True)

    return Response({'message': 'Notifications marked as read.'})
