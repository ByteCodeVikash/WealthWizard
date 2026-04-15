from django.contrib.auth import get_user_model
from django.db.models import Sum, Count
from django.utils.timezone import now

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from .models import ActivityLog
from .serializers import UserCountSerializer, RevenueSerializer, ActivityLogSerializer
from transactions.models import Transaction
from payments.models import Subscription

User = get_user_model()


@api_view(['GET'])
@permission_classes([IsAdminUser])
def user_statistics(request):
    data = {
        'total_users': User.objects.count(),
        'premium_users': User.objects.filter(is_premium=True).count(),
    }
    serializer = UserCountSerializer(data)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAdminUser])
def revenue_statistics(request):
    total_revenue = Transaction.objects.aggregate(Sum('amount'))['amount__sum'] or 0
    monthly_revenue = (
        Transaction.objects.filter(created_at__month=now().month)
        .aggregate(Sum('amount'))['amount__sum'] or 0
    )
    data = {'total_revenue': total_revenue, 'monthly_revenue': monthly_revenue}
    serializer = RevenueSerializer(data)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAdminUser])
def activity_logs(request):
    logs = ActivityLog.objects.all().order_by('-timestamp')[:50]
    serializer = ActivityLogSerializer(logs, many=True)
    return Response(serializer.data)
