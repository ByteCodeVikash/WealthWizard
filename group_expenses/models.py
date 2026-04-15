from django.db import models
from django.conf import settings


class Group(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class GroupMember(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='members')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} in {self.group.name}"


class GroupExpense(models.Model):
    SPLIT_TYPE_CHOICES = [
        ('equal', 'Equal'),
        ('custom', 'Custom'),
    ]

    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='group_expenses', null=True, blank=True)
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=50)
    date = models.DateField()
    paid_by = models.ForeignKey(GroupMember, on_delete=models.CASCADE, related_name='expenses_paid')
    split_members = models.ManyToManyField(GroupMember, related_name='split_expenses', blank=True)
    split_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    split_type = models.CharField(max_length=50, choices=SPLIT_TYPE_CHOICES, default='equal')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.description


class Settlement(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, null=True, blank=True, related_name='settlements')
    expense = models.ForeignKey(
        GroupExpense, on_delete=models.CASCADE, null=True, blank=True, related_name='settlements'
    )
    member = models.ForeignKey(GroupMember, on_delete=models.CASCADE, related_name='settlements')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    is_settled = models.BooleanField(default=False)
    settled_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.member} — {self.amount} ({'settled' if self.is_settled else 'pending'})"
