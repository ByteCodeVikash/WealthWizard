"""
URL configuration for the AI-Powered Personal Finance Tracker.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    # Django admin
    path('django-admin/', admin.site.urls),

    # JWT Authentication
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Users & Auth
    path('api/users/', include('users.urls')),

    # Transactions & Budgets
    path('api/transactions/', include('transactions.urls')),

    # Payments & Recurring payments
    path('api/payments/', include('payments.urls')),

    # Group Expenses
    path('api/group-expenses/', include('group_expenses.urls')),

    # Insights & Savings Goals
    path('api/insights/', include('insights.urls')),

    # Analytics (admin stats)
    path('api/analytics/', include('analytics.urls')),

    # Frontend (session-based dashboard views)
    path('', include('frontend.urls')),

    # Admin Dashboard (session-based admin panel)
    path('admin-panel/', include('admin_dashboard.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT if hasattr(settings, 'STATIC_ROOT') else None)
