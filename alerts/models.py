from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models import Q
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models import Q

class Team(models.Model):
    """Represents a team in the organization."""
    name = models.CharField(max_length=200)
    def __str__(self):
        return self.name

class Alert(models.Model):
    """Alert model for notifications. Extensible for future delivery channels."""
    SEVERITY_CHOICES = [('info','Info'),('warning','Warning'),('critical','Critical')]
    DELIVERY_CHOICES = [('in-app','In-App'),('email','Email'),('sms','SMS')]
    title = models.CharField(max_length=255)
    message = models.TextField()
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='info')
    delivery_type = models.CharField(max_length=20, choices=DELIVERY_CHOICES, default='in-app')
    start = models.DateTimeField(default=timezone.now)
    expiry = models.DateTimeField(null=True, blank=True)
    reminder_enabled = models.BooleanField(default=True)
    reminder_frequency_minutes = models.IntegerField(default=120)  # default 2 hours
    visible_to_org = models.BooleanField(default=True)
    visible_teams = models.ManyToManyField(Team, blank=True)
    visible_users = models.ManyToManyField(User, blank=True, related_name='explicit_alerts')
    archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_active(self):
        """Returns True if alert is currently active."""
        now = timezone.now()
        if self.archived:
            return False
        if self.start and self.start > now:
            return False
        if self.expiry and self.expiry < now:
            return False
        return True

    def audience_users(self):
        """Returns queryset of users targeted by this alert (org, team, user)."""
        qs = User.objects.none()
        if self.visible_to_org:
            qs = User.objects.all()
        # Team-based targeting is not implemented in MVP (unless you add a team field to User)
        if self.visible_users.exists():
            qs = qs | self.visible_users.all()
        return qs.distinct()

    def __str__(self):
        return f"{self.title} ({self.severity})"

class NotificationDelivery(models.Model):
    """Log of each alert sent to a user (for analytics, extensible for channels)."""
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    sent_at = models.DateTimeField(auto_now_add=True)
    channel = models.CharField(max_length=50, default='in-app')
    delivered = models.BooleanField(default=True)  # delivered in MVP means recorded
    # track whether this delivery resulted in a user being notified (for analytics)
    def __str__(self):
        return f"Delivery {self.alert_id} -> {self.user_id} at {self.sent_at}"

class UserAlertPreference(models.Model):
    """Tracks read/unread/snoozed state for each alert per user (State pattern)."""
    STATE_CHOICES = [('unread','Unread'), ('read','Read'), ('snoozed','Snoozed')]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE)
    state = models.CharField(max_length=20, choices=STATE_CHOICES, default='unread')
    snoozed_until = models.DateField(null=True, blank=True)  # date until which snooze is active (inclusive)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user','alert')
