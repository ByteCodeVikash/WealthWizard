from django.db import models
from django.conf import settings
from django.utils.timezone import now


class Notification(models.Model):
    RECIPIENT_CHOICES = [
        ('all', 'All Users'),
        ('premium', 'Premium Users'),
        ('free', 'Free Users'),
    ]

    # For targeted (user-specific) notifications
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications',
    )
    # For broadcast notifications (all / premium / free)
    recipients = models.CharField(
        max_length=10,
        choices=RECIPIENT_CHOICES,
        default='all',
        blank=True,
    )
    title = models.CharField(max_length=255, blank=True)
    message = models.TextField()
    status = models.CharField(max_length=10, default='sent')
    is_read = models.BooleanField(default=False)
    timestamp = models.DateTimeField(default=now)

    def __str__(self):
        if self.user:
            return f"{self.user.username} — {self.title or self.message[:50]}"
        return f"Broadcast ({self.recipients}) — {self.title or self.message[:50]}"
