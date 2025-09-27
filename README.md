# Alerting & Notification Platform

## Overview
A lightweight, modular alerting and notification system for organizations. Supports admin-configurable alerts, user control (read/snooze), visibility targeting, and analytics. Extensible for future delivery channels.

## Setup Instructions

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Apply migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
3. **Seed demo data:**
   ```bash
   python manage.py seed_data
   ```
   - Creates users: `admin` (adminpass), `alice` (password123), `bob` (password123)
   - Creates teams: Engineering, Marketing
   - Creates sample alerts
4. **Run the server:**
   ```bash
   python manage.py runserver
   ```

## Authentication
- **User Login:** [`/alerts/login/`](http://127.0.0.1:8000/alerts/login/) (login as `alice` or `bob`)
- **User Logout:** [`/alerts/logout/`](http://127.0.0.1:8000/alerts/logout/)
- **User Dashboard:** [`/alerts/user/`](http://127.0.0.1:8000/alerts/user/) (requires login)
- **Admin Dashboard:** [`/alerts/admin-dashboard/`](http://127.0.0.1:8000/alerts/admin-dashboard/) (login as `admin`)
- **Django Admin:** [`/admin/`](http://127.0.0.1:8000/admin/) (login as `admin`)

## API Endpoints

### Admin APIs
- **Create/List/Update Alerts:**
  - `/api/admin/alerts/` (DRF router, or use Django admin at `/admin/`)
- **Analytics Dashboard:**
  - `/api/analytics/` (GET)
- **Trigger Reminders (demo):**
  - `/api/trigger_reminders/` (POST)

### User APIs
- **Fetch Alerts:**
  - `/api/alerts/` (GET)
- **Mark Alert as Read:**
  - `/api/alerts/<id>/mark_read/` (POST)
- **Snooze Alert for Today:**
  - `/api/alerts/<id>/snooze/` (POST)

## Features
- Admin: Create, update, archive alerts; set visibility (org/user); filter and analytics
- User: View, read, snooze alerts; dashboard with state
- Analytics: System-wide metrics, severity breakdown
- Seed data for quick demo/testing
- Extensible for future channels (email/SMS)

## Notes
- Team-based alert targeting is not enabled in MVP unless you extend the User model to include a team field.
- No Profile dependency remains; all code is functional and error-free.

## Extending
- Add new delivery channels by extending the Alert model and delivery logic
- Add custom reminder logic or scheduling as needed
- To enable team targeting, add a team field to the User model and update `audience_users()` logic in `Alert`

---
For any issues or feature requests, contact the maintainer or open an issue.

