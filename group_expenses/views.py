from rest_framework import viewsets
from .models import Group, GroupExpense, GroupMember, Settlement
from .serializers import GroupSerializer, GroupExpenseSerializer, GroupMemberSerializer, SettlementSerializer
from django.shortcuts import render
from django.http import HttpResponseRedirect
from django.urls import reverse


def group_expenses_view(request):
    return render(request, 'frontend/group_expenses.html')


def group_dashboard(request, group_id):
    try:
        group = Group.objects.get(id=group_id)
        group_members = GroupMember.objects.filter(group=group)
        expenses = GroupExpense.objects.filter(group=group).order_by('-date')[:5]
        balances = Settlement.objects.filter(group=group)

        return render(request, 'group_expenses/group_dashboard.html', {
            'group': group,
            'group_members': group_members,
            'expenses': expenses,
            'balances': balances,
        })
    except Group.DoesNotExist:
        return render(request, 'error.html', {'error': 'Group not found'})


def add_expense(request, group_id):
    if request.method == 'POST':
        description = request.POST.get('description')
        amount = request.POST.get('amount')
        category = request.POST.get('category')
        date = request.POST.get('date')
        split_type = request.POST.get('splitType', 'equal')
        paid_by = request.POST.get('paid_by')

        if not description or not amount:
            return render(request, 'frontend/group_expenses.html', {
                'error': 'Description and amount are required.'
            })

        amount = float(amount)

        expense = GroupExpense.objects.create(
            description=description,
            amount=amount,
            category=category,
            date=date,
            split_type=split_type,
            paid_by_id=paid_by,
            group_id=group_id,
        )

        if split_type == 'equal':
            members = GroupMember.objects.filter(group_id=group_id)
            member_count = members.count()
            split_amount = amount / member_count if member_count > 0 else 0
            expense.split_amount = split_amount
            expense.save()

            for member in members:
                Settlement.objects.create(
                    group_id=group_id,
                    member_id=member.id,
                    amount=split_amount,
                    expense=expense,
                )

        return HttpResponseRedirect(reverse('group_expenses:group_dashboard', args=[group_id]))

    return render(request, 'frontend/group_expenses.html')


class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer


class GroupExpenseViewSet(viewsets.ModelViewSet):
    queryset = GroupExpense.objects.all()
    serializer_class = GroupExpenseSerializer


class GroupMemberViewSet(viewsets.ModelViewSet):
    queryset = GroupMember.objects.all()
    serializer_class = GroupMemberSerializer


class SettlementViewSet(viewsets.ModelViewSet):
    queryset = Settlement.objects.all()
    serializer_class = SettlementSerializer
