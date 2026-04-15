from rest_framework import serializers
from .models import Group, GroupExpense, GroupMember, Settlement


class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ['id', 'name', 'description', 'created_at']


class GroupMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroupMember
        fields = ['id', 'group', 'user', 'joined_at']


class GroupExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroupExpense
        fields = [
            'id', 'group', 'paid_by', 'description', 'category',
            'amount', 'split_type', 'split_amount', 'date', 'created_at',
        ]


class SettlementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Settlement
        fields = ['id', 'group', 'expense', 'member', 'amount', 'is_settled', 'settled_at']
