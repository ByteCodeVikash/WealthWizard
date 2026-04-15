from rest_framework import serializers
from .models import Transaction, Budget, BudgetHistory, Category


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'user', 'name']


class TransactionSerializer(serializers.ModelSerializer):
    currency = serializers.CharField(required=False, default='INR')
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Transaction
        fields = [
            'id', 'date', 'category', 'category_name', 'category_type',
            'currency', 'amount', 'description', 'created_at', 'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']


class BudgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Budget
        fields = ['id', 'user', 'category', 'monthly_limit', 'created_at']
        read_only_fields = ['user', 'created_at']


class BudgetHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BudgetHistory
        fields = '__all__'
