from django.contrib.auth.decorators import login_required
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AdminAlertViewSet, alerts_dashboard, UserAlertsAPI, snooze_alert, mark_read, trigger_reminders, analytics, user_login, user_logout
from django.shortcuts import render


# Router for admin alert management
router = DefaultRouter()
router.register('admin/alerts', AdminAlertViewSet, basename='admin-alerts')

urlpatterns = [
    # Admin APIs
    path('', include(router.urls)),
    # User APIs
    path('alerts/', UserAlertsAPI.as_view()),
    path('alerts/<int:alert_id>/snooze/', snooze_alert),
    path('alerts/<int:alert_id>/mark_read/', mark_read),
    # Reminder simulation
    path('trigger_reminders/', trigger_reminders),
    # Analytics dashboard
    path('analytics/', analytics),
    # Frontend dashboards
    path('dashboard/', alerts_dashboard),
    path("login/", user_login, name="login"),
    path("logout/", user_logout, name="logout"),
    path("user/", login_required(lambda r: render(r, "alerts/useralerts.html"))),
    path("admin-dashboard/", lambda r: render(r, "alerts/admin_dashboard.html")),
]
