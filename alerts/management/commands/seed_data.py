from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from alerts.models import Team, Alert
from django.utils import timezone
from datetime import timedelta

class Command(BaseCommand):
    help = 'Seed teams, users, and sample alerts'

    def handle(self, *args, **options):
        """Seeds teams, users, and sample alerts for demo/testing."""
        # Teams
        eng, _ = Team.objects.get_or_create(name='Engineering')
        mkt, _ = Team.objects.get_or_create(name='Marketing')
        # Users
        if not User.objects.filter(username='alice').exists():
            alice = User.objects.create_user('alice','alice@example.com','password123')
            alice.profile.team = eng; alice.profile.save()
        if not User.objects.filter(username='bob').exists():
            bob = User.objects.create_user('bob','bob@example.com','password123')
            bob.profile.team = mkt; bob.profile.save()
        # Admin user
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin','admin@example.com','adminpass')

        # Sample alerts (future-proof: delivery_type, reminder_frequency)
        Alert.objects.get_or_create(
            title='Maintenance Window', message='Planned maintenance tonight', severity='info',
            start=timezone.now()-timedelta(hours=1), delivery_type='in-app', reminder_frequency_minutes=120
        )
        Alert.objects.get_or_create(
            title='Security Notice', message='Change your passwords', severity='warning',
            start=timezone.now()-timedelta(hours=2), delivery_type='in-app', reminder_frequency_minutes=120
        )
        self.stdout.write(self.style.SUCCESS('Seeded data. Users: alice/bob (password: password123), admin/adminpass'))
