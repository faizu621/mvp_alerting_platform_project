from django.contrib.auth import authenticate, login, logout as django_logout
from django.http import HttpResponseRedirect
# Login view for users
def user_login(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return HttpResponseRedirect('/alerts/user/')
        else:
            error = 'Invalid credentials.'
    return render(request, 'alerts/login.html', {'error': error})

# Logout view for users
def user_logout(request):
    django_logout(request)
    return HttpResponseRedirect('/alerts/login/')
from rest_framework import viewsets, permissions, status, generics
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from django.contrib.auth.models import User
from django.db import transaction
from .models import Team, Alert, NotificationDelivery, UserAlertPreference
from .serializers import TeamSerializer, AlertSerializer, NotificationDeliverySerializer, UserAlertPreferenceSerializer
from django.shortcuts import render, get_object_or_404
from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from datetime import date

class AdminAlertViewSet(viewsets.ModelViewSet):
    """Admin API for managing alerts (CRUD, filter, archive)."""
    queryset = Alert.objects.all().order_by('-created_at')
    serializer_class = AlertSerializer
    permission_classes = [IsAdminUser]
    filterset_fields = ['severity','archived','delivery_type']

@api_view(['GET'])
def alerts_dashboard(request):
    # simple frontend dashboard template
    return render(request, 'alerts/dashboard.html')

class UserAlertsAPI(APIView):
    """User API to fetch active alerts, with state and snooze info."""
    def get(self, request):
        user = request.user
        alerts = Alert.objects.filter(archived=False)
        # filter active and audience
        active = [a for a in alerts if a.is_active() and user in a.audience_users()]
        # build user preference mapping
        prefs = {p.alert_id: p for p in UserAlertPreference.objects.filter(user=user, alert__in=active)}
        response = []
        for a in active:
            pref = prefs.get(a.id)
            state = pref.state if pref else 'unread'
            snoozed_until = pref.snoozed_until if pref else None
            response.append({
                'id': a.id,
                'title': a.title,
                'message': a.message,
                'severity': a.severity,
                'delivery_type': a.delivery_type,
                'start': a.start,
                'expiry': a.expiry,
                'state': state,
                'snoozed_until': snoozed_until,
            })
        return Response(response)

@api_view(['POST'])
def snooze_alert(request, alert_id):
    """User snoozes an alert for the current day."""
    user = request.user
    a = get_object_or_404(Alert, pk=alert_id)
    today = date.today()
    pref, _ = UserAlertPreference.objects.get_or_create(user=user, alert=a)
    pref.state = 'snoozed'
    pref.snoozed_until = today
    pref.save()
    return Response({'status':'snoozed','snoozed_until':str(pref.snoozed_until)})

@api_view(['POST'])
def mark_read(request, alert_id):
    """User marks an alert as read."""
    user = request.user
    a = get_object_or_404(Alert, pk=alert_id)
    pref, _ = UserAlertPreference.objects.get_or_create(user=user, alert=a)
    pref.state = 'read'
    pref.snoozed_until = None
    pref.save()
    return Response({'status':'read'})

@api_view(['POST'])
def trigger_reminders(request):
    """Simulate reminder delivery for all eligible alerts/users (demo for scheduler)."""
    now = timezone.now()
    sent = 0
    alerts = Alert.objects.filter(reminder_enabled=True, archived=False)
    for a in alerts:
        if not a.is_active():
            continue
        recipients = a.audience_users()
        for u in recipients:
            # check snooze
            pref, _ = UserAlertPreference.objects.get_or_create(user=u, alert=a)
            if pref.state == 'snoozed' and pref.snoozed_until == date.today():
                continue
            # create a delivery record
            NotificationDelivery.objects.create(alert=a, user=u, channel=a.delivery_type)
            # ensure userpref exists and is unread
            if pref.state != 'read':
                pref.state = 'unread'
                pref.save()
            sent += 1
    return Response({'sent': sent})

@api_view(['GET'])
def analytics(request):
    """Aggregated system-wide metrics for dashboard analytics."""
    total_alerts = Alert.objects.count()
    deliveries = NotificationDelivery.objects.count()
    read = UserAlertPreference.objects.filter(state='read').count()
    snoozed = UserAlertPreference.objects.filter(state='snoozed').count()
    by_severity = {}
    for sev, _ in Alert.SEVERITY_CHOICES:
        by_severity[sev] = Alert.objects.filter(severity=sev).count()
    return Response({
        'total_alerts': total_alerts,
        'deliveries': deliveries,
        'read': read,
        'snoozed': snoozed,
        'by_severity': by_severity
    })
